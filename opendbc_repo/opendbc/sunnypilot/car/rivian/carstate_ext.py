"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
import math
import time
from enum import StrEnum

from opendbc.car import Bus, structs
from opendbc.can.parser import CANParser
from opendbc.car.common.conversions import Conversions as CV
from opendbc.car.rivian.values import DBC
from opendbc.sunnypilot.car.rivian.values import RivianFlagsSP

ButtonType = structs.CarState.ButtonEvent.Type
GearShifter = structs.CarState.GearShifter

MAX_SET_SPEED = 85 * CV.MPH_TO_MS
MIN_SET_SPEED = 20 * CV.MPH_TO_MS
RIVIAN_UP1_MAX_TAP_FRAMES = 20          # 400 ms at 50 Hz (0x162 VDM_AdasSts)
RIVIAN_LOW_SPEED_SHIFT_GUARD_MS = 2.5   # ~5.6 mph low-speed Drive->Reverse quick-shift guard


class CarStateExt:
  def __init__(self, CP: structs.CarParams, CP_SP: structs.CarParamsSP):
    self.CP = CP
    self.CP_SP = CP_SP

    self.set_speed = 10
    self.increase_button = False
    self.decrease_button = False
    self.distance_button = 0
    self.increase_counter = 0
    self.decrease_counter = 0

    self.vdm_user_adas_request = 0
    self._up1_gesture_valid = False
    self._up1_frames = 0
    self._up1_gesture_cruise_enabled = False
    self._up1_release_types: list = []
    self.frame = 0
    self._last_param_refresh = 0.0
    self.stalk_up1_action = 0
    self.speed_click_step = 0
    self.steer_override_sensitivity = 1
    self.steer_driver_allowance = 80
    self.steer_driver_pressed_threshold = 0.85
    self.steer_torsion_threshold = 2.5
    self.initial_cruise_speed_kph = 40.0
    self.regen_blending_enabled = True
    self.tsr_speed_limit = 0.0

    # lazy openpilot imports: opendbc must stay importable standalone (safety test suite)
    from openpilot.common.params import Params
    from openpilot.sunnypilot.mads.helpers import read_steering_mode_param
    self.params = Params()
    # Fork decision (deviates from AdventurePilot, which seeds DISENGAGE on a first install): the Rivian default is the
    # stock MadsSteeringMode default, REMAIN_ACTIVE, so lateral steers through braking in turns. Pushing the stalk to
    # UP_2 is the reliable full disengage. Never write this param here: the user's choice in settings always wins.
    self.steering_mode_on_brake = read_steering_mode_param(CP, CP_SP, self.params)
    self._refresh_params()

  @staticmethod
  def _parse_int_param(val, default: int) -> int:
    if val in (None, "", b""):
      return default
    try:
      return int(val)
    except Exception:
      return default

  def _refresh_params(self):
    self._last_param_refresh = time.monotonic()
    if self.params is None:
      return
    try:
      self.stalk_up1_action = self._parse_int_param(self.params.get("RivianStalkUp1Action"), 0)
    except Exception:
      self.stalk_up1_action = 0

    try:
      self.speed_click_step = self._parse_int_param(self.params.get("RivianSpeedClickStep"), 0)
    except Exception:
      self.speed_click_step = 0

    try:
      sensitivity = self._parse_int_param(self.params.get("RivianSteerOverrideSensitivity"), 1)
    except Exception:
      sensitivity = 1
    self.steer_override_sensitivity = sensitivity

    try:
      init_kph = self.params.get("InitialCruiseSpeedKph", return_default=True)
      self.initial_cruise_speed_kph = float(init_kph) if init_kph not in (None, "", b"") else 40.0
    except Exception:
      self.initial_cruise_speed_kph = 40.0

    try:
      blend_val = self.params.get("RivianRegenBlendingControl", return_default=True)
      if blend_val is None or blend_val in ("", b""):
        self.regen_blending_enabled = True
      elif isinstance(blend_val, bool):
        self.regen_blending_enabled = blend_val
      elif isinstance(blend_val, (str, bytes)):
        self.regen_blending_enabled = blend_val not in ("0", b"0", "false", "False", b"false", b"False")
      else:
        self.regen_blending_enabled = bool(blend_val)
    except Exception:
      self.regen_blending_enabled = True

    if sensitivity == 0:
      self.steer_driver_allowance = 60
      self.steer_driver_pressed_threshold = 0.65
      self.steer_torsion_threshold = 2.0
    elif sensitivity == 2:
      # Driver torque allowance cannot exceed panda safety limit (100 in rivian.h);
      # keep pressed threshold at 1.00 Nm and torsion at 3.0 Nm so angle-to-torque handoff occurs before EPAS error 12.
      self.steer_driver_allowance = 100
      self.steer_driver_pressed_threshold = 1.00
      self.steer_torsion_threshold = 3.0
    else:
      self.steer_driver_allowance = 80
      self.steer_driver_pressed_threshold = 0.85
      self.steer_torsion_threshold = 2.5

  def _resolve_up1_event_types(self, cruise_enabled: bool = True) -> list:
    # When ACC is not engaged, UP_1 always toggles MADS lateral (ButtonType.lkas)
    # so Mode B stays functional and 100% synchronized with Panda safety (!cruise_engaged_prev).
    if not cruise_enabled:
      return [ButtonType.lkas]
    if self.stalk_up1_action == 1:
      # Cancel ACC / longitudinal while keeping MADS lateral active
      return [ButtonType.cancel]
    if self.stalk_up1_action == 2:
      # Disengage All (both lateral and longitudinal)
      return [ButtonType.cancel, ButtonType.altButton2]
    # MADS Toggle (Default)
    return [ButtonType.lkas]

  def _emit_up1_event(self, pressed: bool, cruise_enabled: bool = True) -> list:
    return [structs.CarState.ButtonEvent(pressed=pressed, type=t) for t in self._resolve_up1_event_types(cruise_enabled)]

  def update_stalk_controls(self, ret: structs.CarState, can_parsers: dict[StrEnum, CANParser]) -> list:
    cp = can_parsers[Bus.pt]
    if hasattr(cp, "vl_all") and "VDM_AdasSts" in cp.vl_all:
      vdm_samples = [int(v) for v in cp.vl_all["VDM_AdasSts"]["VDM_UserAdasRequest"]]
    else:
      vdm_samples = [int(cp.vl["VDM_AdasSts"]["VDM_UserAdasRequest"])]

    button_events = []

    # Flush release events queued by a prior UP_1 tap-release pulse
    if self._up1_release_types:
      up2_active = (self.vdm_user_adas_request == 2) or (2 in vdm_samples)
      for t in self._up1_release_types:
        if up2_active and t == ButtonType.altButton2:
          continue
        button_events.append(structs.CarState.ButtonEvent(pressed=False, type=t))
      self._up1_release_types = []

    in_drive = ret.gearShifter == GearShifter.drive
    if isinstance(cp, CANParser):
      prndl_req = int(cp.vl["VDM_PropStatus"]["VDM_Prndl_Request"])
    else:
      prndl_req = int(cp.vl.get("VDM_PropStatus", {}).get("VDM_Prndl_Request", 0))
    prndl_req_ok = prndl_req in (0, 4)
    low_speed_gas_shift = (not ret.cruiseState.enabled) and bool(ret.gasPressed) and (ret.vEgo < RIVIAN_LOW_SPEED_SHIFT_GUARD_MS)
    if not in_drive or not prndl_req_ok or low_speed_gas_shift:
      self._up1_gesture_valid = False

    for vdm in vdm_samples:
      # Signal UP_2 state via altButton2 so car_specific.py can fire lkasDisable
      # and suppress pcmEnable. UP_2 disengages ACC; without this, MADS can persist
      # in Mode B (lateral only) after ACC cancels.
      if vdm == 2 and self.vdm_user_adas_request != 2:
        button_events.append(structs.CarState.ButtonEvent(pressed=True, type=ButtonType.altButton2))
      elif vdm != 2 and self.vdm_user_adas_request == 2:
        button_events.append(structs.CarState.ButtonEvent(pressed=False, type=ButtonType.altButton2))

      # Signal UP_1 action only on a clean release (1 -> 0) within 20 frames (400 ms at 50 Hz)
      # while in Drive, preventing multi-frame Drive -> Reverse sweeps or Neutral holds from toggling MADS.
      if vdm == 1:
        if self.vdm_user_adas_request not in (1, 2):
          # In default MADS Toggle mode (0), DISENGAGE steering mode (2) with ACC on
          # suppresses UP_1 so stock ACC cancels natively while MADS stays active.
          suppressed = self.stalk_up1_action == 0 and self.steering_mode_on_brake == 2 and ret.cruiseState.enabled
          if in_drive and prndl_req_ok and not low_speed_gas_shift and not suppressed:
            self._up1_gesture_valid = True
            self._up1_frames = 1
            self._up1_gesture_cruise_enabled = bool(ret.cruiseState.enabled)
          else:
            self._up1_gesture_valid = False
            self._up1_frames = 0
        elif self._up1_gesture_valid:
          if not in_drive or not prndl_req_ok or low_speed_gas_shift or self._up1_frames >= RIVIAN_UP1_MAX_TAP_FRAMES:
            self._up1_gesture_valid = False
          else:
            self._up1_frames += 1
      else:
        if vdm == 0 and self._up1_gesture_valid and in_drive and prndl_req_ok and not low_speed_gas_shift:
          types = self._resolve_up1_event_types(self._up1_gesture_cruise_enabled)
          for t in types:
            button_events.append(structs.CarState.ButtonEvent(pressed=True, type=t))
          self._up1_release_types = list(types)
        self._up1_gesture_valid = False
        self._up1_frames = 0

      self.vdm_user_adas_request = vdm

    return button_events

  def update_longitudinal_upgrade(self, ret: structs.CarState, can_parsers: dict[StrEnum, CANParser]) -> list:
    cp_park = can_parsers[Bus.alt]
    cp_adas = can_parsers[Bus.adas]
    cp = can_parsers[Bus.pt]

    button_events = []

    prev_increase_button = self.increase_button
    prev_decrease_button = self.decrease_button

    if self.CP.openpilotLongitudinalControl:
      # distance scroll wheel
      right_scroll = cp_park.vl["WheelButtons_Fwd"]["RightButton_Scroll"]
      if right_scroll != 255:
        if self.distance_button != right_scroll:
          button_events.append(structs.CarState.ButtonEvent(pressed=False, type=ButtonType.gapAdjustCruise))
        self.distance_button = right_scroll

      # button logic for set-speed
      self.increase_button = cp_park.vl["WheelButtons_Fwd"]["RightButton_RightClick"] == 2
      self.decrease_button = cp_park.vl["WheelButtons_Fwd"]["RightButton_LeftClick"] == 2

      self.increase_counter = self.increase_counter + 1 if self.increase_button else 0
      self.decrease_counter = self.decrease_counter + 1 if self.decrease_button else 0

      metric = cp_adas.vl["Cluster"]["Cluster_Unit"] == 0
      conversion = CV.KPH_TO_MS if metric else CV.MPH_TO_MS
      long_press_step = 10.0 if metric else 5.0
      short_press_delta = (5.0 if self.speed_click_step == 1 else 1.0) * conversion
      set_speed_converted = self.set_speed * (CV.MS_TO_KPH if metric else CV.MS_TO_MPH)

      if self.increase_button:
        if self.increase_counter % 66 == 0:
          self.set_speed = (int(math.ceil((set_speed_converted + 1) / long_press_step)) * long_press_step) * conversion
        elif not prev_increase_button:
          self.set_speed += short_press_delta

      if self.decrease_button:
        if self.decrease_counter % 66 == 0:
          self.set_speed = (int(math.floor((set_speed_converted - 1) / long_press_step)) * long_press_step) * conversion
        elif not prev_decrease_button:
          self.set_speed -= short_press_delta

      if not ret.cruiseState.enabled:
        self.set_speed = max(ret.vEgoCluster, self.initial_cruise_speed_kph * CV.KPH_TO_MS)

      # VDM_UserAdasRequest: 0=IDLE, 1=UP_1, 2=UP_2, 3=DOWN_1, 4=DOWN_2
      stalk_down = int(cp.vl["VDM_AdasSts"]["VDM_UserAdasRequest"]) in (3, 4)
      if stalk_down:
        # Mimic Rivian ACC: stalk down sets speed to current speed (never decreases)
        self.set_speed = max(self.set_speed, ret.vEgoCluster)

      self.set_speed = max(MIN_SET_SPEED, min(self.set_speed, MAX_SET_SPEED))
      ret.cruiseState.speed = self.set_speed

    if self.CP_SP.flags & RivianFlagsSP.LONGITUDINAL_HARNESS_UPGRADE:
      ret.leftBlindspot = cp_park.vl["BSM_BlindSpotIndicator_Fwd"]["BSM_BlindSpotIndicator_Left"] != 0
      ret.rightBlindspot = cp_park.vl["BSM_BlindSpotIndicator_Fwd"]["BSM_BlindSpotIndicator_Right"] != 0

    return button_events

  def update_speed_limit(self, ret_sp: structs.CarStateSP, can_parsers: dict[StrEnum, CANParser]) -> float:
    if not (self.CP_SP.flags & RivianFlagsSP.HAS_TSR):
      ret_sp.speedLimit = 0.0
      self.tsr_speed_limit = 0.0
      return 0.0

    cp_adas = can_parsers[Bus.adas]
    tsr = cp_adas.vl["ACM_tsrCmd"]
    tsr_status = int(tsr["ACM_tsrStatus"])
    raw_speed = int(tsr["ACM_tsrSpdDisClsMain"])
    metric = cp_adas.vl["Cluster"]["Cluster_Unit"] == 0
    max_valid_speed = 200 if metric else 120

    # ACM_tsrStatus: 0=Valid, 1=Invalid/Failure, 2=Temp_Unavailable
    # ACM_tsrSpdDisClsMain: 0=No_Recognition, 253=Unlimited, 254=Reserved, 255=Invalid
    if tsr_status == 0 and 1 <= raw_speed <= max_valid_speed:
      conversion = CV.KPH_TO_MS if metric else CV.MPH_TO_MS
      speed_limit = float(raw_speed * conversion)
    else:
      speed_limit = 0.0

    ret_sp.speedLimit = speed_limit
    self.tsr_speed_limit = speed_limit
    return speed_limit

  def update_ext(self, ret: structs.CarState, can_parsers: dict[StrEnum, CANParser],
                 ret_sp: structs.CarStateSP | None = None) -> None:
    self.frame += 1
    if self.frame % 100 == 0 and (time.monotonic() - self._last_param_refresh) >= 1.0:
      self._refresh_params()

    button_events = []
    if self.CP_SP.flags & RivianFlagsSP.LONGITUDINAL_HARNESS_UPGRADE:
      button_events.extend(self.update_longitudinal_upgrade(ret, can_parsers))

    button_events.extend(self.update_stalk_controls(ret, can_parsers))
    ret.buttonEvents = button_events

    if ret_sp is not None:
      self.update_speed_limit(ret_sp, can_parsers)

  @staticmethod
  def get_parser(CP, CP_SP) -> dict[StrEnum, CANParser]:
    messages = {}

    if CP_SP.flags & RivianFlagsSP.LONGITUDINAL_HARNESS_UPGRADE:
      messages[Bus.alt] = CANParser(DBC[CP.carFingerprint][Bus.alt], [], 1)

    return messages
