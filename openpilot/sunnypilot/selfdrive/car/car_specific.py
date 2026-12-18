"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""

from openpilot.cereal import log, custom
from opendbc.car import structs

from opendbc.car.chrysler.values import RAM_DT
from openpilot.selfdrive.selfdrived.events import Events
from openpilot.sunnypilot.selfdrive.selfdrived.events import EventsSP

EventName = log.OnroadEvent.EventName
EventNameSP = custom.OnroadEventSP.EventName
GearShifter = structs.CarState.GearShifter
ButtonType = structs.CarState.ButtonEvent.Type


class CarSpecificEventsSP:
  def __init__(self, CP: structs.CarParams, CP_SP: structs.CarParamsSP):
    self.CP = CP
    self.CP_SP = CP_SP

    self.low_speed_alert = False
    self._rivian_up2_active = False
    self._rivian_up2_disable_pending = False
    self._rivian_prev_in_park = False
    self._rivian_park_disable_pending = False
    self._rivian_prev_in_reverse = False
    self._rivian_reverse_disable_pending = False
    self._rivian_prev_in_neutral = False
    self._rivian_neutral_disable_pending = False
    if self.CP.brand == 'rivian':
      from openpilot.common.params import Params
      from openpilot.sunnypilot.mads.helpers import read_steering_mode_param
      self._rivian_steering_mode_on_brake = read_steering_mode_param(CP, CP_SP, Params())

  def update(self, CS: structs.CarState, events: Events):
    events_sp = EventsSP()

    if self.CP.brand == 'chrysler':
      if self.CP.carFingerprint in RAM_DT:
        # remove belowSteerSpeed event from CarSpecificEvents as RAM_DT uses a different logic
        if events.has(EventName.belowSteerSpeed):
          events.remove(EventName.belowSteerSpeed)

        # TODO-SP: use if/elif to have the gear shifter condition takes precedence over the speed condition
        # TODO-SP: add 1 m/s hysteresis
        if CS.vEgo >= self.CP.minEnableSpeed:
          self.low_speed_alert = False
        if self.CP.minEnableSpeed >= 14.5 and CS.gearShifter != GearShifter.drive:
          self.low_speed_alert = True
      if self.low_speed_alert:
        events.add(EventName.belowSteerSpeed)

    elif self.CP.brand == 'toyota':
      if self.CP.openpilotLongitudinalControl:
        if CS.cruiseState.standstill and not CS.brakePressed and self.CP_SP.enableGasInterceptor:
          if events.has(EventName.resumeRequired):
            events.remove(EventName.resumeRequired)

    elif self.CP.brand == 'rivian':
      in_park = CS.gearShifter == GearShifter.park
      up2_edge = False
      for be in CS.buttonEvents:
        if be.type == ButtonType.altButton2:
          self._rivian_up2_active = be.pressed
          if be.pressed:
            events_sp.add(EventNameSP.lkasDisable)
            self._rivian_up2_disable_pending = True
            up2_edge = True
      if not up2_edge and self._rivian_up2_disable_pending:
        events_sp.add(EventNameSP.lkasDisable)
        self._rivian_up2_disable_pending = False

      if in_park and not self._rivian_prev_in_park:
        events_sp.add(EventNameSP.lkasDisable)
        self._rivian_park_disable_pending = True
      elif in_park and self._rivian_park_disable_pending:
        events_sp.add(EventNameSP.lkasDisable)
        self._rivian_park_disable_pending = False
      if not in_park:
        self._rivian_park_disable_pending = False
      self._rivian_prev_in_park = in_park

      in_reverse = CS.gearShifter == GearShifter.reverse
      if in_reverse and not self._rivian_prev_in_reverse:
        events_sp.add(EventNameSP.lkasDisable)
        self._rivian_reverse_disable_pending = True
      elif in_reverse and self._rivian_reverse_disable_pending:
        events_sp.add(EventNameSP.lkasDisable)
        self._rivian_reverse_disable_pending = False
      if not in_reverse:
        self._rivian_reverse_disable_pending = False
      self._rivian_prev_in_reverse = in_reverse

      in_neutral = CS.gearShifter == GearShifter.neutral
      if in_neutral and not self._rivian_prev_in_neutral:
        events_sp.add(EventNameSP.lkasDisable)
        self._rivian_neutral_disable_pending = True
      elif in_neutral and self._rivian_neutral_disable_pending:
        events_sp.add(EventNameSP.lkasDisable)
        self._rivian_neutral_disable_pending = False
      if not in_neutral:
        self._rivian_neutral_disable_pending = False
      self._rivian_prev_in_neutral = in_neutral

      if self._rivian_up2_active or in_park or in_reverse or in_neutral:
        events.remove(EventName.pcmEnable)

      if CS.steerFaultPermanent or CS.vehicleSensorsInvalid or CS.espActive or CS.espDisabled:
        events_sp.add(EventNameSP.lkasDisable)
        events.remove(EventName.pcmEnable)

      from openpilot.sunnypilot.mads.helpers import MadsSteeringModeOnBrake
      explicit_disable = (
        events_sp.has(EventNameSP.lkasDisable) or
        self._rivian_up2_active or
        in_park or
        in_reverse or
        in_neutral or
        CS.steeringDisengage or
        events.has(EventName.steerDisengage) or
        any(be.pressed and be.type in (ButtonType.lkas, ButtonType.cancel, ButtonType.altButton2) for be in CS.buttonEvents)
      )
      if CS.brakePressed and self._rivian_steering_mode_on_brake == MadsSteeringModeOnBrake.PAUSE and not explicit_disable:
        events_sp.add(EventNameSP.silentLkasDisable)

    return events_sp
