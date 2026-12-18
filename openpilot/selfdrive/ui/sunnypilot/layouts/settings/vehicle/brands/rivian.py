"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
import raylib_nb as rl
from openpilot.selfdrive.ui.sunnypilot.layouts.settings.vehicle.brands.base import BrandSettings
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.sunnypilot.widgets.list_view import multiple_button_item_sp, toggle_item_sp
from openpilot.system.ui.widgets.list_view import text_item
from opendbc.car.rivian.values import ModelLine, R1S_WHEELBASE, RivianFlags
from opendbc.sunnypilot.car.interfaces import has_bsm
from opendbc.sunnypilot.car.rivian.values import RivianFlagsSP


class RivianSettings(BrandSettings):
  def __init__(self):
    super().__init__()

    self._angle_status = tr("Standby")
    self._long_status = tr("Standby")
    self._model_status = tr("Detecting...")
    self._gen_status = tr("Detecting...")
    self._radar_status = tr("Standby")
    self._bsm_status = tr("Standby")
    self._tsr_status = tr("Standby")
    self._prev_summary = ""

    # Hardware Diagnostics
    self.angle_harness_item = text_item(
      tr("Lateral Angle Harness (0x1310)"),
      lambda: self._angle_status,
      description=tr("Angle sensor passthrough harness on CAN bus 1 at address 0x1310. Enables openpilot steering control.")
    )
    self.long_harness_item = text_item(
      tr("Longitudinal Harness / XNOR (0x131a)"),
      lambda: self._long_status,
      description=tr("Longitudinal upgrade / XNOR XTREME harness on CAN bus 1 at address 0x131a. Enables radar forwarding, BSM, and openpilot longitudinal control.")  # noqa: E501
    )
    self.model_wheelbase_item = text_item(
      tr("Vehicle Model & Wheelbase"),
      lambda: self._model_status,
      description=tr("Detected Rivian R1 body style and wheelbase from VIN position 4 (R1S: 3.08 m, R1T: 3.45 m). Drives lateral geometry and wheelbase off-tracking compensation.")  # noqa: E501
    )
    self.platform_gen_item = text_item(
      tr("Vehicle Generation"),
      lambda: self._gen_status,
      description=tr("Rivian vehicle electrical architecture generation. Gen 1 includes capacitive steering wheel touch; Gen 2 uses vision/torque driver monitoring.")  # noqa: E501
    )
    self.radar_item = text_item(
      tr("Front Radar (Continental ARS430)"),
      lambda: self._radar_status,
      description=tr("Factory front millimeter-wave radar forwarding 32 object tracks through the longitudinal harness.")
    )
    self.bsm_item = text_item(
      tr("Corner Radar Blind-Spot Monitoring"),
      lambda: self._bsm_status,
      description=tr("Factory corner radar modules forwarding blind-spot monitoring alerts to openpilot.")
    )
    self.tsr_item = text_item(
      tr("Factory Camera TSR (0x370)"),
      lambda: self._tsr_status,
      description=tr("Factory Rivian camera traffic sign recognition feeding Speed Limit Control (SLC).")
    )

    # Control Customizations
    stalk_texts = [tr("MADS Toggle"), tr("Cancel ACC"), tr("Disengage All")]
    self.stalk_up1_item = multiple_button_item_sp(
      tr("Stalk UP_1 Tap Action"),
      tr("Configure the action when flicking the gear stalk up to UP_1 while ACC is engaged: toggle MADS lateral steering, cancel ACC/longitudinal, or disengage both."),  # noqa: E501
      stalk_texts,
      button_width=250,
      param="RivianStalkUp1Action",
      inline=False,
    )

    speed_step_texts = [tr("1 mph / km/h"), tr("5 mph / km/h")]
    self.speed_step_item = multiple_button_item_sp(
      tr("Thumbpad Speed Click Step"),
      tr("Configure the set speed increment when clicking the right steering wheel thumbpad left/right."),
      speed_step_texts,
      button_width=250,
      param="RivianSpeedClickStep",
      inline=False,
    )

    sensitivity_texts = [tr("Light"), tr("Standard"), tr("Firm")]
    self.steer_sensitivity_item = multiple_button_item_sp(
      tr("Driver Override Sensitivity"),
      tr("Adjust steering resistance threshold before openpilot yields to driver intervention. Light allows effortless steering override; Firm holds the lane more rigidly against minor steering touches."),  # noqa: E501
      sensitivity_texts,
      button_width=250,
      param="RivianSteerOverrideSensitivity",
      inline=False,
    )

    self.regen_blending_item = toggle_item_sp(
      title=lambda: tr("Regen & Brake Blending Control"),
      description=lambda: tr("Smooths mild comfort deceleration across Rivian's regen-to-hydraulic iBooster force-blending transitions and cushions regen slip during Bosch ESP Drag Torque Control. Urgent braking always passes straight through."),  # noqa: E501
      param="RivianRegenBlendingControl",
    )

    self.items = [
      self.angle_harness_item,
      self.long_harness_item,
      self.model_wheelbase_item,
      self.platform_gen_item,
      self.radar_item,
      self.bsm_item,
      self.tsr_item,
      self.stalk_up1_item,
      self.speed_step_item,
      self.steer_sensitivity_item,
      self.regen_blending_item,
    ]

  def update_settings(self):
    cp = ui_state.CP
    if cp is not None and cp.brand == "rivian" and cp.carFingerprint != "MOCK":
      # 1. Lateral Angle Harness (0x1310)
      if not cp.dashcamOnly:
        self._angle_status = tr("Connected")
        self.angle_harness_item.action_item.color = rl.Color(120, 220, 120, 255)
      else:
        self._angle_status = tr("Not Detected")
        self.angle_harness_item.action_item.color = rl.Color(220, 120, 120, 255)

      # 2. Longitudinal Harness Upgrade / XNOR XTREME (0x131a)
      if cp.alphaLongitudinalAvailable:
        self._long_status = tr("Connected")
        self.long_harness_item.action_item.color = rl.Color(120, 220, 120, 255)
      else:
        self._long_status = tr("Not Detected")
        self.long_harness_item.action_item.color = rl.Color(200, 200, 200, 255)

      # 3. Vehicle Model & Wheelbase (VIN position 4)
      vin = getattr(cp, "carVin", "") or ""
      is_r1s = (len(vin) >= 4 and vin[3] == ModelLine.R1S.value) or abs(cp.wheelbase - R1S_WHEELBASE) < 0.05
      model_label = "R1S" if is_r1s else "R1T"
      self._model_status = f"{model_label} — {cp.wheelbase:.2f}m"
      self.model_wheelbase_item.action_item.color = rl.Color(120, 220, 120, 255)

      # 4. Vehicle Generation
      is_gen2 = bool(cp.flags & RivianFlags.GEN2)
      self._gen_status = tr("Gen 2 (2025+)") if is_gen2 else tr("Gen 1 (2022–2024)")
      self.platform_gen_item.action_item.color = rl.Color(220, 220, 220, 255)

      # 5. Front Radar
      if not cp.radarUnavailable:
        self._radar_status = tr("32 Tracks Active")
        self.radar_item.action_item.color = rl.Color(120, 220, 120, 255)
      else:
        self._radar_status = tr("Unavailable")
        self.radar_item.action_item.color = rl.Color(200, 200, 200, 255)

      # 6. Corner Radar BSM
      if has_bsm(cp, ui_state.CP_SP):
        self._bsm_status = tr("Active")
        self.bsm_item.action_item.color = rl.Color(120, 220, 120, 255)
      else:
        self._bsm_status = tr("Not Detected")
        self.bsm_item.action_item.color = rl.Color(200, 200, 200, 255)

      # 7. Factory Camera TSR (0x370)
      if ui_state.CP_SP is not None and bool(ui_state.CP_SP.flags & RivianFlagsSP.HAS_TSR):
        self._tsr_status = tr("Active")
        self.tsr_item.action_item.color = rl.Color(120, 220, 120, 255)
      else:
        self._tsr_status = tr("Not Detected")
        self.tsr_item.action_item.color = rl.Color(200, 200, 200, 255)

      # Telemetry / Status summary for Sunnylink
      angle_ok = not cp.dashcamOnly
      long_ok = cp.alphaLongitudinalAvailable
      radar_ok = not cp.radarUnavailable
      bsm_ok = has_bsm(cp, ui_state.CP_SP)
      tsr_ok = ui_state.CP_SP is not None and bool(ui_state.CP_SP.flags & RivianFlagsSP.HAS_TSR)
      gen_str = "Gen 2" if is_gen2 else "Gen 1"
      model_str = f"{model_label} ({cp.wheelbase:.2f}m)"
      summary = (
        f"{model_str} | {gen_str} | Angle: {'OK' if angle_ok else 'None'} | " +
        f"Long: {'OK' if long_ok else 'None'} | Radar: {'32 Tracks' if radar_ok else 'None'} | " +
        f"BSM: {'OK' if bsm_ok else 'None'} | TSR: {'OK' if tsr_ok else 'None'}"
      )
      if summary != self._prev_summary:
        self._prev_summary = summary
        ui_state.params.put("RivianHarnessStatus", summary)
    else:
      standby_color = rl.Color(200, 200, 200, 255)
      self._angle_status = tr("Standby")
      self._long_status = tr("Standby")
      self._model_status = tr("Detecting...")
      self._gen_status = tr("Detecting...")
      self._radar_status = tr("Standby")
      self._bsm_status = tr("Standby")
      self._tsr_status = tr("Standby")
      self.angle_harness_item.action_item.color = standby_color
      self.long_harness_item.action_item.color = standby_color
      self.model_wheelbase_item.action_item.color = standby_color
      self.platform_gen_item.action_item.color = standby_color
      self.radar_item.action_item.color = standby_color
      self.bsm_item.action_item.color = standby_color
      self.tsr_item.action_item.color = standby_color

    # Sync selected button states with Params (e.g. if modified remotely via Sunnylink)
    stalk_val = ui_state.params.get("RivianStalkUp1Action", return_default=True)
    if stalk_val is not None:
      self.stalk_up1_item.action_item.set_selected_button(int(stalk_val))
    speed_val = ui_state.params.get("RivianSpeedClickStep", return_default=True)
    if speed_val is not None:
      self.speed_step_item.action_item.set_selected_button(int(speed_val))
    sens_val = ui_state.params.get("RivianSteerOverrideSensitivity", return_default=True)
    if sens_val is not None:
      self.steer_sensitivity_item.action_item.set_selected_button(int(sens_val))

    # Disable controls while engaged; Thumbpad Speed Click Step also requires openpilot longitudinal control
    engaged = ui_state.engaged
    has_long = cp is None or cp.carFingerprint == "MOCK" or ui_state.has_longitudinal_control
    self.stalk_up1_item.action_item.set_enabled(not engaged)
    self.speed_step_item.action_item.set_enabled(not engaged and has_long)
    self.regen_blending_item.action_item.set_enabled(not engaged and has_long)
    self.steer_sensitivity_item.action_item.set_enabled(not engaged)
