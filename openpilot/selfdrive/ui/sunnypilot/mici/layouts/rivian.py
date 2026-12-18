"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
import time
from collections.abc import Callable

from opendbc.car.rivian.values import ModelLine, R1S_WHEELBASE, RivianFlags
from opendbc.sunnypilot.car.interfaces import has_bsm
from opendbc.sunnypilot.car.rivian.values import RivianFlagsSP

from openpilot.common.params import Params
from openpilot.selfdrive.ui.mici.widgets.button import BigMultiToggle, BigParamControl, GreyBigButton
from openpilot.selfdrive.ui.ui_state import ui_state
from openpilot.system.ui.lib.application import MousePos
from openpilot.system.ui.lib.multilang import tr
from openpilot.system.ui.widgets.scroller import NavScroller

OFFTRACK_GAIN_PRESETS = [0.25, 0.50, 0.75, 1.00]
OFFTRACK_GAIN_LABELS = ["0.25", "0.50", "0.75", "1.00"]


def _format_offroad_status(raw: str | None) -> tuple[str, str]:
  text = (raw or "").strip()
  if not text or text.lower() == "standby":
    return tr("rivian hardware"), tr("standby — connect to\nvehicle for live status")
  parts = [p.strip() for p in text.split("|") if p.strip()]
  if len(parts) >= 2:
    title = f"{parts[0]} · {parts[1]}"
    body_parts = parts[2:]
    lines = []
    for i in range(0, len(body_parts), 2):
      lines.append(" · ".join(body_parts[i:i + 2]))
    return title, "\n".join(lines[:3])
  return tr("rivian hardware"), text


class RivianMultiParamToggle(BigMultiToggle):
  """Multi-option param toggle that resolves non-zero VIRTUAL_PARAMS defaults accurately."""

  def __init__(self, text: str, param: str, options: list[str], default_idx: int = 0,
               select_callback: Callable | None = None, *, description: str = ""):
    super().__init__(text, options, select_callback=select_callback, description=description)
    self._param = param
    self._default_idx = default_idx
    self._params = Params()
    self.refresh()

  def refresh(self):
    raw = self._params.get(self._param, return_default=True)
    if raw not in (None, "", b""):
      try:
        idx = int(raw)
      except (TypeError, ValueError):
        idx = self._default_idx
    else:
      idx = self._default_idx
    idx = max(0, min(len(self._options) - 1, idx))
    self.set_value(self._options[idx])

  def _handle_mouse_release(self, mouse_pos: MousePos):
    super()._handle_mouse_release(mouse_pos)
    new_idx = self._options.index(self.value)
    self._params.put(self._param, new_idx, block=True)


class RivianFloatMultiParamToggle(BigMultiToggle):
  """Multi-option preset toggle backed by a float param (e.g. OfftrackCompensationGain)."""

  def __init__(self, text: str, param: str, presets: list[float], labels: list[str],
               default_value: float = 0.50, select_callback: Callable | None = None, *, description: str = ""):
    assert len(presets) == len(labels) and len(presets) > 0
    super().__init__(text, labels, select_callback=select_callback, description=description)
    self._param = param
    self._presets = list(presets)
    self._default_value = float(default_value)
    self._params = Params()
    self.refresh()

  def refresh(self):
    raw = self._params.get(self._param, return_default=True)
    if raw not in (None, "", b""):
      try:
        val = float(raw)
      except (TypeError, ValueError):
        val = self._default_value
    else:
      val = self._default_value
    nearest_idx = min(range(len(self._presets)), key=lambda i: abs(self._presets[i] - val))
    self.set_value(self._options[nearest_idx])

  def _handle_mouse_release(self, mouse_pos: MousePos):
    super()._handle_mouse_release(mouse_pos)
    new_idx = self._options.index(self.value)
    self._params.put(self._param, float(self._presets[new_idx]), block=True)


class RivianBoolParamControl(BigParamControl):
  """BigParamControl that respects non-False defaults via return_default=True."""

  def __init__(self, text: str, param: str, toggle_callback: Callable | None = None, *, description: str = ""):
    super().__init__(text, param, toggle_callback=toggle_callback, description=description)
    self.refresh()

  def refresh(self):
    val = self.params.get(self.param, return_default=True)
    if val is None:
      self.set_checked(self.params.get_bool(self.param, False))
    else:
      self.set_checked(bool(val))


class RivianLayoutMici(NavScroller):
  def __init__(self):
    super().__init__()
    self._last_refresh = 0.0
    self._prev_summary = ""

    self._firmness_toggle = RivianMultiParamToggle(
      tr("steering firmness"),
      "RivianSteerOverrideSensitivity",
      [tr("light"), tr("standard"), tr("firm")],
      default_idx=1,
      description=tr("Adjust steering override firmness on Rivian R1.\n" +
                     "Light yields effortlessly; Standard is balanced; Firm holds lane center more rigidly within Panda safety limits."),
    )
    self._stalk_up1_toggle = RivianMultiParamToggle(
      tr("stalk up_1 action"),
      "RivianStalkUp1Action",
      [tr("mads toggle"), tr("cancel acc"), tr("disengage all")],
      default_idx=0,
      description=tr("Action on a clean UP_1 stalk tap while ACC is engaged.\n" +
                     "When ACC is off, UP_1 always toggles MADS lateral in Drive."),
    )
    self._mads_toggle = RivianBoolParamControl(
      tr("mads"),
      "Mads",
      description=tr("Enable Modular Assistive Driving System (MADS) for independent lateral steering on Rivian R1."),
    )
    self._mads_brake_toggle = RivianMultiParamToggle(
      tr("mads on brake"),
      "MadsSteeringMode",
      [tr("remain active"), tr("pause"), tr("disengage")],
      default_idx=0,
      description=tr("Lateral steering behavior when pressing the brake pedal with MADS active.\n" +
                     "Remain Active steers through braking turns; UP_2 always fully disengages."),
    )
    self._thumbpad_step_toggle = RivianMultiParamToggle(
      tr("thumbpad step"),
      "RivianSpeedClickStep",
      [tr("1 mph / km/h"), tr("5 mph / km/h")],
      default_idx=0,
      description=tr("Set-speed increment for a single left/right click on the right steering wheel thumbpad (longitudinal control)."),
    )
    self._regen_blending_toggle = RivianBoolParamControl(
      tr("regen blending"),
      "RivianRegenBlendingControl",
      description=tr("Smooths comfort-band deceleration across iBooster regen-to-hydraulic blending and DTC slip.\n" +
                     "Urgent braking always passes straight through."),
    )
    self._offtrack_toggle = RivianBoolParamControl(
      tr("wheelbase comp"),
      "OfftrackCompensationEnabled",
      description=tr("Widens tight turns using R1S/R1T wheelbase geometry to reduce rear-wheel curb cut-in."),
    )
    self._offtrack_gain_toggle = RivianFloatMultiParamToggle(
      tr("wheelbase gain"),
      "OfftrackCompensationGain",
      OFFTRACK_GAIN_PRESETS,
      OFFTRACK_GAIN_LABELS,
      default_value=0.50,
      description=tr("Wheelbase off-tracking compensation gain (0.25 mild to 1.00 full geometric compensation; default 0.50)."),
    )
    self._diag_card = GreyBigButton(
      tr("rivian hardware"),
      tr("standby — connect to\nvehicle for live status"),
      description=tr("Live Rivian R1 model/wheelbase, generation, angle & longitudinal harnesses, radar, BSM, and camera TSR status."),
    )
    self._diag_card._sub_label.set_font_size(28)

    self._scroller.add_widgets([
      self._firmness_toggle,
      self._stalk_up1_toggle,
      self._mads_toggle,
      self._mads_brake_toggle,
      self._thumbpad_step_toggle,
      self._regen_blending_toggle,
      self._offtrack_toggle,
      self._offtrack_gain_toggle,
      self._diag_card,
    ])

    self._refreshable = (
      self._firmness_toggle,
      self._stalk_up1_toggle,
      self._mads_toggle,
      self._mads_brake_toggle,
      self._thumbpad_step_toggle,
      self._regen_blending_toggle,
      self._offtrack_toggle,
      self._offtrack_gain_toggle,
    )

    self._firmness_toggle.set_enabled(lambda: not ui_state.engaged)
    self._stalk_up1_toggle.set_enabled(lambda: not ui_state.engaged)
    self._mads_toggle.set_enabled(lambda: ui_state.is_offroad())
    self._mads_brake_toggle.set_visible(lambda: self._mads_toggle._checked)
    self._mads_brake_toggle.set_enabled(lambda: ui_state.is_offroad())
    self._thumbpad_step_toggle.set_enabled(lambda: not ui_state.engaged and self._has_long())
    self._regen_blending_toggle.set_enabled(lambda: not ui_state.engaged and self._has_long())
    self._offtrack_toggle.set_enabled(lambda: ui_state.is_offroad())
    self._offtrack_gain_toggle.set_visible(lambda: self._offtrack_toggle._checked)
    self._offtrack_gain_toggle.set_enabled(lambda: ui_state.is_offroad())

    ui_state.add_engaged_transition_callback(self._refresh_all)
    self._refresh_all()

  @staticmethod
  def _has_long() -> bool:
    cp = ui_state.CP
    return cp is None or cp.carFingerprint == "MOCK" or ui_state.has_longitudinal_control

  def show_event(self):
    super().show_event()
    self._refresh_all()

  def _update_state(self):
    super()._update_state()
    now = time.monotonic()
    if now - self._last_refresh >= 1.0:
      self._refresh_all()

  def _refresh_all(self):
    self._last_refresh = time.monotonic()
    for widget in self._refreshable:
      widget.refresh()
    self._update_diagnostics()

  def _update_diagnostics(self):
    cp = ui_state.CP
    if cp is not None and cp.brand == "rivian" and cp.carFingerprint != "MOCK":
      vin = getattr(cp, "carVin", "") or ""
      is_r1s = (len(vin) >= 4 and vin[3] == ModelLine.R1S.value) or abs(cp.wheelbase - R1S_WHEELBASE) < 0.05
      model_label = "R1S" if is_r1s else "R1T"
      is_gen2 = bool(cp.flags & RivianFlags.GEN2)
      gen_str = "Gen 2" if is_gen2 else "Gen 1"
      angle_ok = not cp.dashcamOnly
      long_ok = bool(cp.alphaLongitudinalAvailable)
      radar_ok = not cp.radarUnavailable
      bsm_ok = has_bsm(cp, ui_state.CP_SP)
      tsr_ok = ui_state.CP_SP is not None and bool(ui_state.CP_SP.flags & RivianFlagsSP.HAS_TSR)

      title = f"{model_label} {cp.wheelbase:.2f}m · {gen_str}"
      body = (
        f"angle: {'ok' if angle_ok else 'none'} · long: {'ok' if long_ok else 'none'}\n" +
        f"radar: {'32ch' if radar_ok else 'none'} · bsm: {'ok' if bsm_ok else 'none'}\n" +
        f"camera tsr (0x370): {'active' if tsr_ok else 'none'}"
      )
      self._diag_card.set_text(title)
      self._diag_card.set_value(body)

      summary = (
        f"{model_label} ({cp.wheelbase:.2f}m) | {gen_str} | Angle: {'OK' if angle_ok else 'None'} | " +
        f"Long: {'OK' if long_ok else 'None'} | Radar: {'32 Tracks' if radar_ok else 'None'} | " +
        f"BSM: {'OK' if bsm_ok else 'None'} | TSR: {'OK' if tsr_ok else 'None'}"
      )
      if summary != self._prev_summary:
        self._prev_summary = summary
        ui_state.params.put("RivianHarnessStatus", summary)
    else:
      raw_status = ui_state.params.get("RivianHarnessStatus", return_default=True)
      title, body = _format_offroad_status(raw_status if isinstance(raw_status, str) else None)
      self._diag_card.set_text(title)
      self._diag_card.set_value(body)
