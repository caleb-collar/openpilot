#!/usr/bin/env python3
"""Tests for Rivian stalk-sweep hardening, steering firmness, and Comma 4 (mici) UI."""
import importlib
import sys
import types
from types import SimpleNamespace

from opendbc.car import Bus, structs
from opendbc.car.rivian.ext_controller import ExternalController
from opendbc.sunnypilot.car.rivian.carstate_ext import (
  RIVIAN_LOW_SPEED_SHIFT_GUARD_MS,
  RIVIAN_UP1_MAX_TAP_FRAMES,
  CarStateExt,
)
from openpilot.common.params import Params

ButtonType = structs.CarState.ButtonEvent.Type
GearShifter = structs.CarState.GearShifter

IDLE, UP_1, UP_2 = 0, 1, 2


def _make_ext(stalk_action: int = 0, steering_mode: int = 0) -> CarStateExt:
  CP = structs.CarParams.new_message()
  CP.brand = "rivian"
  ext = CarStateExt(CP, structs.CarParamsSP())
  ext.steering_mode_on_brake = steering_mode
  ext.stalk_up1_action = stalk_action
  return ext


def _step(ext: CarStateExt, vdm, *, gear=GearShifter.drive, prndl_req: int = 0,
          cruise_enabled: bool = False, gas_pressed: bool = False, v_ego: float = 10.0,
          use_vl_all: bool = False) -> list:
  ret = structs.CarState()
  ret.gearShifter = gear
  ret.cruiseState.enabled = cruise_enabled
  ret.gasPressed = gas_pressed
  ret.vEgo = v_ego
  if use_vl_all:
    samples = vdm if isinstance(vdm, list) else [vdm]
    last_vdm = samples[-1] if samples else ext.vdm_user_adas_request
    cp = SimpleNamespace(
      vl={"VDM_AdasSts": {"VDM_UserAdasRequest": last_vdm}, "VDM_PropStatus": {"VDM_Prndl_Request": prndl_req}},
      vl_all={"VDM_AdasSts": {"VDM_UserAdasRequest": samples}},
    )
  else:
    cp = SimpleNamespace(
      vl={"VDM_AdasSts": {"VDM_UserAdasRequest": vdm}, "VDM_PropStatus": {"VDM_Prndl_Request": prndl_req}},
    )
  return [(be.type, be.pressed) for be in ext.update_stalk_controls(ret, {Bus.pt: cp})]


class TestRivianStalkSweepHardening:
  def test_multi_frame_drive_to_reverse_sweep_never_fires_lkas(self):
    for hold_frames in (1, 2, 5, 19, 20):
      for action in (0, 1, 2):
        ext = _make_ext(stalk_action=action)
        events = []
        events.append(_step(ext, IDLE))
        for _ in range(hold_frames):
          events.append(_step(ext, UP_1))
        for req in (UP_2, UP_2, UP_1, IDLE, IDLE):
          events.append(_step(ext, req))
        assert all((ButtonType.lkas, True) not in f for f in events), f"hold={hold_frames}, action={action}"
        assert (ButtonType.altButton2, True) in events[1 + hold_frames]

  def test_up1_hold_duration_exact_boundary(self):
    # 20 frames (400 ms at 50 Hz) succeeds on clean release; 21 frames aborts (Neutral shift hold)
    for hold_frames, expect_press in ((1, True), (10, True), (RIVIAN_UP1_MAX_TAP_FRAMES, True),
                                      (RIVIAN_UP1_MAX_TAP_FRAMES + 1, False), (RIVIAN_UP1_MAX_TAP_FRAMES + 5, False)):
      ext = _make_ext()
      _step(ext, IDLE)
      for _ in range(hold_frames):
        assert _step(ext, UP_1) == []
      release_events = _step(ext, IDLE)
      if expect_press:
        assert release_events == [(ButtonType.lkas, True)], f"hold_frames={hold_frames}"
        assert _step(ext, IDLE) == [(ButtonType.lkas, False)]
      else:
        assert release_events == [], f"hold_frames={hold_frames}"
        assert _step(ext, IDLE) == []

  def test_non_drive_gear_and_prndl_request_block_up1(self):
    for gear in (GearShifter.park, GearShifter.reverse, GearShifter.neutral, GearShifter.unknown):
      ext = _make_ext()
      assert _step(ext, IDLE, gear=gear) == []
      assert _step(ext, UP_1, gear=gear) == []
      assert _step(ext, IDLE, gear=gear) == []

    for prndl_req in (1, 2, 3):
      ext = _make_ext()
      assert _step(ext, IDLE, prndl_req=prndl_req) == []
      assert _step(ext, UP_1, prndl_req=prndl_req) == []
      assert _step(ext, IDLE, prndl_req=prndl_req) == []

    # PRNDL request == 4 (Drive) is allowed
    ext_ok = _make_ext()
    assert _step(ext_ok, IDLE, prndl_req=4) == []
    assert _step(ext_ok, UP_1, prndl_req=4) == []
    assert _step(ext_ok, IDLE, prndl_req=4) == [(ButtonType.lkas, True)]

  def test_mid_hold_invalidation_on_empty_vl_all_tick(self):
    # 100 Hz tick between 50 Hz 0x162 frames sees PRNDL_Request=2 (Reverse) -> aborts even if Drive returns before release
    ext = _make_ext()
    assert _step(ext, [IDLE], use_vl_all=True) == []
    assert _step(ext, [UP_1], use_vl_all=True) == []
    assert _step(ext, [], prndl_req=2, use_vl_all=True) == []
    assert _step(ext, [IDLE], prndl_req=0, use_vl_all=True) == []

  def test_low_speed_gas_quick_shift_guard(self):
    # ACC off + gasPressed + vEgo < 2.5 m/s suppresses Mode B UP_1 MADS engagement
    ext_block = _make_ext()
    assert _step(ext_block, IDLE, cruise_enabled=False, gas_pressed=True, v_ego=1.5) == []
    assert _step(ext_block, UP_1, cruise_enabled=False, gas_pressed=True, v_ego=1.5) == []
    assert _step(ext_block, IDLE, cruise_enabled=False, gas_pressed=True, v_ego=1.5) == []

    # At or above threshold (>= 2.5 m/s) with gasPressed: highway Mode B toggle remains allowed
    for speed in (RIVIAN_LOW_SPEED_SHIFT_GUARD_MS, 10.0):
      ext_hwy = _make_ext()
      assert _step(ext_hwy, IDLE, cruise_enabled=False, gas_pressed=True, v_ego=speed) == []
      assert _step(ext_hwy, UP_1, cruise_enabled=False, gas_pressed=True, v_ego=speed) == []
      assert _step(ext_hwy, IDLE, cruise_enabled=False, gas_pressed=True, v_ego=speed) == [(ButtonType.lkas, True)]

    # Standstill without gasPressed: Mode B toggle remains allowed
    ext_still = _make_ext()
    assert _step(ext_still, IDLE, cruise_enabled=False, gas_pressed=False, v_ego=0.0) == []
    assert _step(ext_still, UP_1, cruise_enabled=False, gas_pressed=False, v_ego=0.0) == []
    assert _step(ext_still, IDLE, cruise_enabled=False, gas_pressed=False, v_ego=0.0) == [(ButtonType.lkas, True)]

    # Already engaged with ACC: gasPressed at low speed never blocks canceling/disengaging ACC
    ext_acc = _make_ext(stalk_action=1)
    assert _step(ext_acc, IDLE, cruise_enabled=True, gas_pressed=True, v_ego=1.5) == []
    assert _step(ext_acc, UP_1, cruise_enabled=True, gas_pressed=True, v_ego=1.5) == []
    assert _step(ext_acc, IDLE, cruise_enabled=True, gas_pressed=True, v_ego=1.5) == [(ButtonType.cancel, True)]


class TestRivianSteeringFirmnessTorsion:
  @staticmethod
  def _run_hands_on_frames(torsion_threshold: float, driver_torque_nm: float, frames: int = 12) -> bool:
    erc = ExternalController()
    cs = SimpleNamespace(
      out=structs.CarState(),
      sccm_wheel_touch=None,
      hands_on_level=0,
      steer_torsion_threshold=torsion_threshold,
    )
    cs.out.steeringAngleDeg = 0.0
    cs.out.steeringTorque = driver_torque_nm
    for _ in range(frames):
      erc._update_hands_on(cs)
    return erc.hands_on

  def test_external_controller_honors_torsion_threshold_profiles(self):
    # 2.2 Nm exceeds Light (2.0 Nm) but stays below Standard (2.5 Nm) and Firm (3.0 Nm)
    assert self._run_hands_on_frames(2.0, 2.2) is True
    assert self._run_hands_on_frames(2.5, 2.2) is False
    assert self._run_hands_on_frames(3.0, 2.2) is False

    # 2.7 Nm exceeds Light (2.0 Nm) and Standard (2.5 Nm) but stays below Firm (3.0 Nm)
    assert self._run_hands_on_frames(2.0, 2.7) is True
    assert self._run_hands_on_frames(2.5, 2.7) is True
    assert self._run_hands_on_frames(3.0, 2.7) is False

    # 3.3 Nm exceeds all three profiles
    assert self._run_hands_on_frames(3.0, 3.3) is True


def _load_mici_rivian_module(monkeypatch):
  """Load openpilot.selfdrive.ui.sunnypilot.mici.layouts.rivian headlessly without Raylib."""
  class _FakeBigMultiToggle:
    def __init__(self, text, options, toggle_callback=None, select_callback=None, *, description="", description_icon=None):
      self.text = text
      self._options = list(options)
      self.value = self._options[0]
      self._select_callback = select_callback
      self.description = description

    def set_value(self, value):
      self.value = value

    def set_enabled(self, fn):
      self._enabled_fn = fn

    def set_visible(self, fn):
      self._visible_fn = fn

    def _handle_mouse_release(self, mouse_pos):
      cur_idx = self._options.index(self.value)
      new_idx = (cur_idx + 1) % len(self._options)
      self.set_value(self._options[new_idx])
      if self._select_callback:
        self._select_callback(self.value)

  class _FakeBigParamControl:
    def __init__(self, text, param, toggle_callback=None, *, description="", description_icon=None):
      self.text = text
      self.param = param
      self.params = Params()
      self._checked = self.params.get_bool(self.param, False)
      self.description = description

    def set_checked(self, checked):
      self._checked = checked

    def set_enabled(self, fn):
      self._enabled_fn = fn

    def set_visible(self, fn):
      self._visible_fn = fn

  class _FakeGreyBigButton:
    def __init__(self, text="", value="", icon=None, *, description=""):
      self.text = text
      self.value = value
      self._sub_label = SimpleNamespace(set_font_size=lambda sz: None)

    def set_text(self, text):
      self.text = text

    def set_value(self, value):
      self.value = value

  class _FakeNavScroller:
    def __init__(self):
      self._scroller = SimpleNamespace(_items=[], add_widgets=lambda ws: self._scroller._items.extend(ws))

    def show_event(self):
      pass

    def _update_state(self):
      pass

  fake_ui_state = SimpleNamespace(
    params=Params(),
    engaged=False,
    CP=None,
    CP_SP=None,
    has_longitudinal_control=False,
    is_offroad=lambda: True,
    add_engaged_transition_callback=lambda cb: None,
  )

  btn_mod = types.ModuleType("openpilot.selfdrive.ui.mici.widgets.button")
  btn_mod.BigMultiToggle = _FakeBigMultiToggle
  btn_mod.BigParamControl = _FakeBigParamControl
  btn_mod.GreyBigButton = _FakeGreyBigButton

  ui_state_mod = types.ModuleType("openpilot.selfdrive.ui.ui_state")
  ui_state_mod.ui_state = fake_ui_state

  app_mod = types.ModuleType("openpilot.system.ui.lib.application")
  app_mod.MousePos = tuple

  lang_mod = types.ModuleType("openpilot.system.ui.lib.multilang")
  lang_mod.tr = lambda s: s

  scroller_mod = types.ModuleType("openpilot.system.ui.widgets.scroller")
  scroller_mod.NavScroller = _FakeNavScroller

  monkeypatch.setitem(sys.modules, "openpilot.selfdrive.ui.mici.widgets.button", btn_mod)
  monkeypatch.setitem(sys.modules, "openpilot.selfdrive.ui.ui_state", ui_state_mod)
  monkeypatch.setitem(sys.modules, "openpilot.system.ui.lib.application", app_mod)
  monkeypatch.setitem(sys.modules, "openpilot.system.ui.lib.multilang", lang_mod)
  monkeypatch.setitem(sys.modules, "openpilot.system.ui.widgets.scroller", scroller_mod)
  sys.modules.pop("openpilot.selfdrive.ui.sunnypilot.mici.layouts.rivian", None)
  return importlib.import_module("openpilot.selfdrive.ui.sunnypilot.mici.layouts.rivian"), fake_ui_state


class TestComma4RivianUI:
  def test_multi_param_toggle_resolves_nonzero_default_and_cycles(self, monkeypatch):
    rivian_ui, _ = _load_mici_rivian_module(monkeypatch)
    params = Params()
    params.remove("RivianSteerOverrideSensitivity")

    # Must resolve default 1 ("standard"), never misreading as 0 ("light")
    toggle = rivian_ui.RivianMultiParamToggle("steering firmness", "RivianSteerOverrideSensitivity",
                                              ["light", "standard", "firm"], default_idx=1)
    assert toggle.value == "standard"

    # Tap cycles: standard (1) -> firm (2) -> light (0) -> standard (1)
    toggle._handle_mouse_release((0, 0))
    assert toggle.value == "firm"
    assert params.get("RivianSteerOverrideSensitivity") == 2

    toggle._handle_mouse_release((0, 0))
    assert toggle.value == "light"
    assert params.get("RivianSteerOverrideSensitivity") == 0

    # External write (e.g. Sunnylink) picked up by refresh()
    params.put("RivianSteerOverrideSensitivity", 1, block=True)
    toggle.refresh()
    assert toggle.value == "standard"

  def test_float_multi_param_toggle_default_and_cycle(self, monkeypatch):
    rivian_ui, _ = _load_mici_rivian_module(monkeypatch)
    params = Params()
    params.remove("OfftrackCompensationGain")

    toggle = rivian_ui.RivianFloatMultiParamToggle(
      "wheelbase gain", "OfftrackCompensationGain",
      rivian_ui.OFFTRACK_GAIN_PRESETS, rivian_ui.OFFTRACK_GAIN_LABELS, default_value=0.50,
    )
    assert toggle.value == "0.50"

    toggle._handle_mouse_release((0, 0))
    assert toggle.value == "0.75"
    assert abs(params.get("OfftrackCompensationGain") - 0.75) < 1e-6

    params.put("OfftrackCompensationGain", 0.90, block=True)
    toggle.refresh()
    assert toggle.value == "1.00"

  def test_bool_param_control_resolves_default_true_and_false(self, monkeypatch):
    rivian_ui, _ = _load_mici_rivian_module(monkeypatch)
    params = Params()
    params.remove("Mads")
    params.remove("RivianRegenBlendingControl")
    params.remove("OfftrackCompensationEnabled")

    mads_ctrl = rivian_ui.RivianBoolParamControl("mads", "Mads")
    regen_ctrl = rivian_ui.RivianBoolParamControl("regen blending", "RivianRegenBlendingControl")
    offtrack_ctrl = rivian_ui.RivianBoolParamControl("wheelbase comp", "OfftrackCompensationEnabled")

    assert mads_ctrl._checked is True
    assert regen_ctrl._checked is True
    assert offtrack_ctrl._checked is False

  def test_vehicle_layout_get_brand_defaults_to_rivian(self, monkeypatch):
    fake_ui_state = SimpleNamespace(params=Params(), CP=None)
    fake_ui_state.params.remove("CarPlatformBundle")

    # Stub tici UI widget dependencies so VehicleLayout.get_brand() runs headlessly
    for mod_name, attrs in (
      ("openpilot.system.ui.lib.multilang", {"tr": lambda s: s}),
      ("openpilot.system.ui.widgets", {"Widget": object}),
      ("openpilot.system.ui.widgets.list_view", {"ButtonAction": object}),
      ("openpilot.system.ui.widgets.scroller_tici", {"Scroller": object}),
      ("openpilot.selfdrive.ui.sunnypilot.layouts.settings.vehicle.brands.factory", {"BrandSettingsFactory": object}),
      ("openpilot.selfdrive.ui.sunnypilot.layouts.settings.vehicle.platform_selector",
       {"PlatformSelector": object, "LegendWidget": object}),
      ("openpilot.system.ui.sunnypilot.widgets.list_view", {"ListItemSP": object}),
      ("openpilot.selfdrive.ui.ui_state", {"ui_state": fake_ui_state}),
    ):
      m = types.ModuleType(mod_name)
      for k, v in attrs.items():
        setattr(m, k, v)
      monkeypatch.setitem(sys.modules, mod_name, m)

    sys.modules.pop("openpilot.selfdrive.ui.sunnypilot.layouts.settings.vehicle", None)
    vehicle_mod = importlib.import_module("openpilot.selfdrive.ui.sunnypilot.layouts.settings.vehicle")
    assert vehicle_mod.VehicleLayout.get_brand() == "rivian"

    fake_ui_state.CP = SimpleNamespace(carFingerprint="MOCK", brand="mock")
    assert vehicle_mod.VehicleLayout.get_brand() == "rivian"
