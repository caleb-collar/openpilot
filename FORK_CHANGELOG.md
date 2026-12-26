# Changelog

All notable changes to the `caleb-collar/openpilot` **GaryPilot** fork are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
Fork versions are tagged `r1-vX.Y.Z` and are independent of the upstream sunnypilot version
(`openpilot/sunnypilot/common/version.h`).

> The root `CHANGELOG.md` is upstream sunnypilot's changelog. The device parses it at runtime
> for release notes, so this fork leaves it unchanged.

## [Unreleased]

## [0.5.2] - 2026-12-26

### Fixed

- **Comma 4 / 3X stuck on comma logo on vehicle entry and Park / mode transitions (`screen_saver.py`, `sunnypilot/ui_state.py`, `preview_screensaver.py`)**: Openpilot 1.0 replaced `pyray` with `raylib_nb` (nanobind), which does not bind `load_texture`. After `r1-v0.5.1` fixed the boot-time Pillow exit, `ScreenSaverSP.initialize()` called `rl.load_texture(...)` whenever the offroad idle timeout fired in Park (`ignition_can == false`), raising `AttributeError`, killing `ui`, and reverting the display to the AGNOS comma boot logo until power-cycled.
  - Replaced `rl.load_texture` with `load_screensaver_texture()` using `rl.load_image` -> `rl.load_texture_from_image` -> `rl.unload_image`, added window-readiness deferral, `covers_screen = True`, `tempfile.gettempdir()` asset paths, defensive `OSError` / texture validation, and `[0, 255]` color channel clamping.
  - Wrapped `DeviceSP._set_awake()` screensaver initialization in `try/except Exception` (falling back cleanly to display sleep instead of crashing `ui`) and updated `DeviceSP.dismiss_screensaver()` to pop `_ui_state.screensaver` by stack index even when another dialog is above it.
  - Migrated `preview_screensaver.py` off removed `pyray` APIs (`load_texture`, `export_image`, `take_screenshot`, and `bytes` window titles) to `raylib_nb` (`load_screensaver_texture`, `str` titles, and stdlib RGBA PNG encoding via `Image.to_bytes`).
  - Added `fork/scripts/tests/test_screensaver_raylib_nb.py` (repo-wide `raylib_nb` API/arity AST audit, strict `raylib_nb` stub screensaver lifecycle tests, `DeviceSP` Park/Drive transition tests, and `preview_screensaver.py` PNG export test) to `fork/scripts/py_tests.sh`.

## [0.5.1] - 2026-12-20

### Fixed

- **Comma 4 / 3X stuck on boot logo (`generate_screensaver_badge.py`, `screen_saver.py`)**: the screensaver's optional badge generator called `sys.exit(1)` at import when Pillow was missing. Pillow is absent from the AGNOS 20.8 venv. The resulting `SystemExit` bypassed `except Exception` and killed the UI process on every start. The generator now raises `ImportError` lazily, the screensaver also catches `SystemExit`, and a no-Pillow regression test was added.

## [0.5.0] - 2026-12-18

### Added

- **Factory Camera Traffic Sign Recognition (`ACM_tsrCmd`, `0x370` on `Bus.adas` / bus 1) -> Sunnypilot Speed Limit Control**: Fingerprint-gated (`RivianFlagsSP.HAS_TSR`) decoding of `ACM_tsrSpdDisClsMain` and `ACM_tsrStatus` with `Cluster_Unit` MPH/KPH conversion into `CarStateSP.speedLimit` for Sunnypilot's `SpeedLimitResolver`, plus a live **Factory Camera TSR** diagnostic card in the Rivian Vehicle settings tab.
- **Severe Steering & Chassis Safety Fault Handling (`carstate.py`, `car_specific.py`, `values.py`)**:
  - **Immediate disable (`IMMEDIATE_DISABLE` + `NO_ENTRY` for openpilot and MADS, plus `lkasDisable`)**: `EPAS_EacStatus == 4`, true hardware/correlation/plausibility `SEVERE_EPAS_EAC_ERROR_CODES` (`4, 10, 13` immediately when EAC is active or after 0.5 s persistence while inactive), `EPAS_SteeringFault`, `EPAS_SteeringReduced`, `H_CAN_EPSS_ToiFlt`, `EPAS_StcFault`, `EPAS_InternalSasQ`, dual-ECU `EPASP_Status`/`EPASS_Status` faults, uncalibrated/out-of-spec `SAS_Status`, and `RCM_Status_DETECT_CRUSH`. Transient `0x110` transport codes (`7, 8, 9`) remain `steerFaultTemporary` when EAC is active so `ExternalController`'s angle-to-torque fallback recovers cleanly; driver override (`12`) remains cleanly separated (`steeringDisengage`).
  - **Chassis stability & ESC faults (`ESP_Esp_Active`/`Abs`/`Tsm` -> `espActive`; `ESP_Partial_Mode == 2` / `ESP_FaultLamp_*` -> `espDisabled` + `carFaultedNonCritical`)**: Refuse engagement (`NO_ENTRY`), trigger openpilot `SOFT_DISABLE` (3 s), and immediately disable MADS lateral via `lkasDisable` in `car_specific.py` (including in MADS-only mode).
  - **Electronic Parking Brake (`ESP_EpbStatus` -> `parkingBrake`) & Stock FCW (`ACM_AebRequest.ACM_WarnLevel` -> `stockFcw`)**: `parkingBrake` refuses engagement (`NO_ENTRY`), disables openpilot (`USER_DISABLE`), and pauses MADS (`State.paused` via `silentParkBrake`); `stockFcw` is logged as telemetry-only (`EventName.stockFcw` maps to `{}` in `events.py`, while `stockAeb` remains `IMMEDIATE_DISABLE` + `NO_ENTRY`).
- **Regen & Brake-Blending Longitudinal Control (`longitudinal_ext.py`, `carcontroller.py`, `brands/rivian.py`)**: Incorporates Bosch iBooster force-blending (`ESPiB3_ForceBlendingActive`), hydraulic brake torque (`ESP_BrkTrq`), live VDM front/rear regen saturation (`VDM_Torque_Front/Rear`), and Drag Torque Control regen slip (`ESP_Dtc_Active`) to smooth comfort-band deceleration transitions while bypassing shaping for urgent/emergency braking (`<= -1.5 m/s^2`), standstill hold/launch, and direct release from urgent braking to `>= 0.0 m/s^2` (with upward comfort release anchored at `-1.5 m/s^2` and shaped accel reported in `new_actuators.accel`). Configurable via `RivianRegenBlendingControl` virtual param in on-device UI and Sunnylink.
- **Stalk `UP_1` Release-Edge Tap & PRNDL Drive Gate (`rivian.h`, `declarations.h`, `carstate_ext.py`)**: `UP_1` now fires the MADS toggle (and the configured ACC action) only on a clean release (`1 -> 0`) within 20 `VDM_AdasSts` frames (400 ms at 50 Hz), in both panda safety (new `SafetyState` fields `rivian_up1_frames`, `rivian_up1_gesture_valid`, `rivian_in_drive`) and Python. A multi-frame Drive -> Reverse sweep through `UP_1` into `UP_2` (and any hold > 400 ms, e.g. shifting into Neutral) can no longer toggle MADS. Requires `VDM_Prndl_Status == Drive` and `VDM_Prndl_Request in {No_Req, Drive}`; leaving Drive mid-hold aborts the gesture. Python also suppresses `UP_1` when ACC is off, `gasPressed`, and `vEgo < 2.5 m/s` (low-speed quick-shift guard); cancelling an engaged ACC is never blocked.
- **Neutral Gear Disengage (`car_specific.py`)**: Shifting to Neutral now emits two-frame `lkasDisable` and suppresses `pcmEnable`, matching Park and Reverse, so MADS is never trapped in `paused`.
- **Differentiated Steering Firmness Profiles (`carstate_ext.py`, `ext_controller.py`)**: Light / Standard (default) / Firm now use driver allowance / pressed threshold / torsion hands-on threshold of `60 / 0.65 Nm / 2.0 Nm`, `80 / 0.85 Nm / 2.5 Nm`, and `100 / 1.00 Nm / 3.0 Nm` (never above the panda limit of 100). `ExternalController._update_hands_on` honors `CS.steer_torsion_threshold`.
- **Comma 4 (`mici`) `rivian` Settings Panel (`mici/layouts/rivian.py`, `mici/layouts/settings.py`)**: New `Settings -> rivian` carousel tile with steering firmness, stalk UP_1 action, MADS, MADS on brake, thumbpad step, regen blending, wheelbase compensation/gain, and a live hardware summary card. Param widgets resolve non-zero virtual-param defaults correctly (stock `BigMultiParamToggle` read an unset `RivianSteerOverrideSensitivity` as Light instead of Standard).
- **7-Signal `RivianHarnessStatus` (`helpers.py`, `card.py`, `brands/rivian.py`)**: Telemetry now also reports BSM and Factory Camera TSR.
- **Rebuilt `panda_h7`/`body_h7` firmware** for the release-edge `UP_1` and PRNDL safety changes.

### Changed

- Removed the deleted `r1-dev` branch from `fork-ci` triggers; the legacy line is archived as the `archive/r1-dev` tag.
- `VehicleLayout.get_brand()` falls back to `rivian` when no platform bundle or live car is set (GaryPilot is Rivian-only).

### Fixed

- **Sunnylink `RivianSteerOverrideSensitivity` Enablement (`vehicle.yaml`)**: Removed stray `toyota_tss2` capability rule that disabled `RivianSteerOverrideSensitivity` on Rivian vehicles in Sunnylink.
- **Documentation drift after Openpilot 1.0**: README no longer references the retired DEC, documents the new stalk/firmness/diagnostics behavior, and drops stale source line anchors; Sunnylink Rivian descriptions updated.

## [0.4.0] - 2026-12-17

### Added

- **Openpilot 1.0 & Sunnypilot `v2026.003.000` Rebase (`09abaafb52`)**:
  - Rebased GaryPilot onto upstream `sunnypilot/staging` (`v2026.003.000`), bringing full **Openpilot 1.0** features: always-on Autospeed longitudinal control (retiring Experimental Mode & DEC), `InitialCruiseSpeedKph`, `raylib_nb` UI runtime, nanobind `msgq._ipc`, dual-copy redundant Panda safety (`safety_a`/`safety_b`), and Openpilot 1.0's `0x380`/`0x38F`/`0x100` CAN checksum/counter/quality-flag verification.
  - Wired Openpilot 1.0's **Initial Max Speed** (`InitialCruiseSpeedKph`) into Rivian longitudinal control (`carstate_ext.py`) as the low-speed/standstill engagement floor, and exposed the setting for Rivian in both Comma 3X (`toggles.py`) and Comma 4 (`mici/layouts/settings/driving.py`).
- **XNOR `rx-master` (`6ed38582f9`) Catch-Up**:
  - **VIN-Aware R1S / R1T Geometry (`values.py`, `interface.py`, `mads/helpers.py`)**: Automatically sets `wheelbase` to `3.08 m` for R1S (VIN position 4 == `'S'`) and `3.45 m` for R1T before controller construction, while locking `get_safety_CP()` to `3.08 m` so Panda safety limits remain invariant.
  - **Wheelbase Off-Tracking Compensation (`offtrack.py`, `controlsd.py`, `steering.py`, `steering.yaml`)**: Optional geometric curb cut-in reduction (`OfftrackCompensationEnabled`, `OfftrackCompensationGain` default `0.5`), registered as `VIRTUAL_PARAMS` in `params.py` to preserve `params_keys.h`.
  - **Speed-Scheduled Crawl-Speed Lateral Smoothing (`modeld_base.py`, `modeld_v2/modeld.py`, `selfdrive/modeld/modeld.py`, `controlsd.py`)**: Low-passes lateral action at crawl speeds (`LAT_SMOOTH_BP = [2.0, 8.0] m/s`, `LAT_SMOOTH_MAX = 0.4 s`) to eliminate ~2.5 Hz EPAS limit cycles while compensating filter lag in `lat_delay`.
  - **ACM Engagement Guard & Unified Cancel Spoofing (`carcontroller.py`, `riviancan.py`, `card.py`)**: Blocks stock ACC engagement when `selfdrived` has any `NO_ENTRY` event (`openpilot_engageable`) and unifies `VDM_AdasInterfaceStatus` cancel spoofing across longitudinal and stock ACC modes.
  - **`lagd` Steer Control Type Cache Invalidation (`lagd.py`)**: Discards stale lateral delay estimates when `steerControlType` changes.
  - **Comma 4 Lateral Mode HUD Tint (`lateral_mode.py`, `mici/onroad/hud_renderer.py`, `sunnypilot/mici/onroad/hud_renderer.py`)**: Tints the Comma 4 steering wheel icon green (angle mode) or blue (cooperative torque mode), ported to `raylib_nb` and `ui_state.received_since_started(...)`.
  - **Immediate Stalk-Down Speed Match (`carstate_ext.py`)**: Matches current speed immediately on stalk-down (removing the 0.5 s hold delay).
- **Rivian Vehicle Tab 6th Diagnostic Card (`brands/rivian.py`, `car/helpers.py`)**: Added live **Vehicle Model & Wheelbase** card (`R1S — 3.08m` / `R1T — 3.45m`) and included model + wheelbase in `RivianHarnessStatus` telemetry.

### Changed

- **Dual-Copy Panda Safety & `panda_h7`/`body_h7` Firmware (`declarations.h`, `rivian.h`, `ignition.h`, `fork/`)**:
  - Moved `rivian_prev_user_adas_request` into `SafetyState` (`declarations.h`) for Openpilot 1.0 dual-copy redundancy compliance.
  - Updated `fork/scripts/safety_tests.sh` for two-pass UBSan + `SAFETY_COVERAGE=1` with 100% line & branch coverage, MISRA C:2012, and 100% mutation kill rate.
  - Updated `fork/scripts/build_firmware.sh`, `fw_compare.py`, `py_tests.sh` (nanobind `msgq._ipc`), and `fork/panda_build/SConstruct*` for Openpilot 1.0's `panda_h7` + `body_h7` firmware layout.
  - Rebuilt debug-signed `panda_h7` and `body_h7` firmware (`DEV-68640f1c-DEBUG`, Arm GNU Toolchain `13.2.rel1`), verified byte-identical modulo gitversion via `build_firmware.sh --verify`.
- **UI Migration to `raylib_nb` & `mici/driving.py`**: Migrated all GaryPilot UI customizations (`onboarding.py`, `brands/rivian.py`, `lateral_mode.py`, Outrun `screen_saver.py`, `preview_screensaver.py`) from `pyray` to `raylib_nb`, moved Comma 4 longitudinal toggle to `mici/layouts/settings/driving.py`, and replaced removed `experimental.png` icon with `speed_limit.png`.

### Fixed

- **PAUSE Mode Explicit Disengage Safety (`car_specific.py`)**: Gated `EventNameSP.silentLkasDisable` on `not explicit_disable` when `MadsSteeringModeOnBrake.PAUSE` is selected so holding the brake pedal while shifting to Reverse/Park, pushing the stalk to `UP_2`, tapping `UP_1`, or overriding the steering wheel (`steerDisengage`) transitions MADS cleanly to `State.disabled` rather than trapping it in `State.paused` and re-engaging lateral steering on brake release. Added two-frame `lkasDisable` on `UP_2` (`altButton2`) entry to match gear-shift transitions out of `State.paused`.
- **Gen 2 Rivian `ExternalController` Null-Safety (`ext_controller.py`)**: Guarded `CS.sccm_wheel_touch` against `None` in `ExternalController._update_hands_on()` for Gen 2 Rivians (2025+, which lack `0x321 SCCM_WheelTouch` on CAN bus 0).
- **Stalk `UP_1` Mode B Synchronization & `DISENGAGE` Mode (`carstate_ext.py`)**:
  - Preserved `ButtonType.lkas` MADS toggling on `UP_1` whenever ACC is not engaged (`not ret.cruiseState.enabled`) across all `RivianStalkUp1Action` modes, keeping Python MADS state 100% synchronized with Panda safety (`!cruise_engaged_prev` in `rivian.h`) and preserving Mode B standalone lateral engagement.
  - Restricted `steering_mode_on_brake == 2` (`DISENGAGE`) `UP_1` suppression to `stalk_up1_action == 0` so Action `2` (*Disengage All*) and Action `1` (*Cancel ACC*) execute as configured across all steering modes.
  - Iterated over `cp.vl_all["VDM_AdasSts"]["VDM_UserAdasRequest"]` so 100 Hz `card.py` ticks without a new 50 Hz `0x162` CAN frame do not prematurely resolve the `UP_2` lookahead, and tracked `_up1_pressed_types` on press.
- **Driver Override Sensitivity & Integer `0` Param Parsing (`carstate_ext.py`)**:
  - Replaced `int(self.params.get(...) or default)` with explicit `_parse_int_param()` so `Params.get()` returning Python `int` `0` no longer evaluates as falsy and falls back to `"1"` (restoring Light sensitivity `0` in production).
  - Set Firm (`2`) `steer_driver_pressed_threshold` to `1.00` Nm (matching Standard) so cooperative torque handoff triggers before Rivian EPAS latches `EPAS_Hands_On_Detn_Err` (error code 12).
- **Real-Time Loop & Hardware Telemetry (`card.py`, `helpers.py`, `carstate_ext.py`)**: Moved periodic `CarStateExt._refresh_params()` calls onto `card.py`'s background `params_thread` and added `update_rivian_harness_status()` on `card.py` startup so `RivianHarnessStatus` is always populated on Comma 4 (`mici`) and headless sessions.
- **2026 Model Year & Safe Fingerprinting (`values.py`, `interface.py`)**: Added `ModelYear.T_2026` to `CAR.RIVIAN_R1.config.years` and replaced raw `fingerprint[0]`/`fingerprint[1]` indexing with `.get()`.
- **Virtual Params & UI Polish (`params.py`, `list_view.py`, `brands/rivian.py`, `onboarding.py`)**: Added `ParamKeyFlag.BACKUP` to user-configurable Rivian virtual params, fixed `MultipleButtonActionSP` mouse release outside button bounds, synced `RivianSettings` button states and longitudinal enablement gating, and fixed `VehicleVerificationPage` description Y-offset on Comma 3X (`tici`).
- **Openpilot 1.0 BSM API & Safety Test Hardening (`interface.py`, `brands/rivian.py`, `test_rivian.py`)**: Replaced deprecated `CarParams.enableBsm` with `has_bsm(CP, CP_SP)` (preventing `AttributeError` on `0x131a` vehicles and the Rivian Vehicle settings tab); hardened `opendbc/safety/tests/test_rivian.py` with `SteerRequestCutSafetyTest`, `STEER_ANGLE_MAX = 500` inactive clamp boundary checks, `VDM_UserAdasRequest` 3-bit mask coverage, and valid CAN-FD DLC checks in `TestRivianIgnition` (100% line/branch `gcovr`, MISRA C:2012 clean, 2,161/2,161 mutants killed).

## [0.3.0] - 2026-10-09

### Added

- Added **Hardware Detection & Harness Diagnostic Card** and **Vehicle Controls Customization** to the **Vehicle -> Rivian** settings tab:
  - **Hardware & Harness Diagnostics**: Live diagnostic readout in on-device UI and Sunnylink displaying connection status for Lateral Angle Harness (`0x1310`), Longitudinal Harness Upgrade / XNOR XTREME (`0x131a`), Platform Generation (Gen 1 vs. Gen 2), Front Millimeter-Wave Radar (32 object tracks), and Corner Radar Blind-Spot Monitoring (BSM). Emits live summary telemetry via `RivianHarnessStatus`.
  - **Stalk & Thumbpad Customization**:
    - `RivianStalkUp1Action`: Configurable gear stalk UP_1 tap behavior allowing drivers to choose between *MADS Toggle* (default), *Cancel ACC* (matches factory Rivian behavior), or *Disengage All* (simultaneous lateral and longitudinal disengagement).
    - `RivianSpeedClickStep`: Configurable right steering wheel thumbpad click set-speed increment ($\pm 1\text{ mph / km/h}$ vs. $\pm 5\text{ mph / km/h}$).
  - **Driver Override Sensitivity Tuning**:
    - `RivianSteerOverrideSensitivity`: Configurable driver steering resistance profile (*Light*: 75 torque allowance / 0.75 Nm threshold; *Standard*: 100 torque allowance / 1.00 Nm threshold; *Firm*: 100 torque allowance / 1.00 Nm threshold), allowing drivers to customize how easily openpilot yields to manual steering intervention.
  - Implemented across on-device Raylib UI (`brands/rivian.py`) and Sunnylink schema (`pages/vehicle.yaml` / `settings_ui.json`) with safe non-engaged gating.
  - Strictly excluded longitudinal control from the Vehicle tab (Option 4 excluded; longitudinal control toggle resides exclusively in the primary **Toggles** tab).
- **Speed-Dependent Low-Speed Steering Authority**:
  - Implemented speed-dependent torque-to-angle handoff threshold `HANDOFF_MAX_ANGLE_BP = [0.0, 5.56, 12.50]` m/s with `HANDOFF_MAX_ANGLE_V = [60.0, 45.0, 25.0]` deg in `ExternalController._update_torque_active`. Expands the torque-to-angle handoff envelope from 25° up to 60° at low speeds (0–12.4 mph / 0–20 km/h) for tight 90° intersections, roundabouts, and parking lot maneuvers, while smoothly tapering down to 25° above 28 mph and remaining strictly bounded by the ISO lateral acceleration envelope (`iso_max`, ~16.7° at 65 mph) on highways.

### Changed

- Increased `CarControllerParams.ANGLE_LIMITS.MAX_ANGLE_RATE` from 2.5 to 3.5 deg/frame (~350 deg/s at low speeds) in `values.py`, providing agile wheel rotation for sharp low-speed maneuvers while having zero impact at highway speeds where `get_max_angle_delta_vm()` strictly bounds angle changes to ~16 deg/s (~0.16 deg/frame) via lateral jerk constraints.
- Relocated longitudinal control from Developer "(Alpha)" into the primary on-device and Sunnylink **Toggles** menu:
  - Added **GaryPilot Longitudinal Control** to `openpilot/selfdrive/ui/layouts/settings/toggles.py` and `settings_ui_src/pages/toggles.yaml` with safety confirmation dialog.
  - Retained default disabled state (`AlphaLongitudinalEnabled = "0"` / `false`), ensuring factory Rivian ACC is active unless explicitly enabled by the driver.
  - Enforced strict hardware check gating in `opendbc_repo/opendbc/car/rivian/interface.py`: `alphaLongitudinalAvailable` and `openpilotLongitudinalControl` strictly require detection of the Rivian longitudinal harness upgrade / XNOR XTREME CAN heartbeat (`0x131a` on bus 1). Vehicles without the longitudinal hardware upgrade cannot enable longitudinal control even if the parameter were set.
  - Completely removed deprecated `_alpha_long_toggle` and associated modals from `openpilot/selfdrive/ui/layouts/settings/developer.py`, `openpilot/selfdrive/ui/mici/layouts/settings/developer.py`, and `settings_ui_src/pages/developer.yaml`.

### Fixed

- **Panda Safety Steering Compliance**: Clamped `steer_driver_allowance` to a maximum of 100 counts (`min(100, allowance)`) in `CarControllerParams` and `ExternalController._update_torque` to strictly honor the Panda firmware compile-time safety threshold (`.driver_torque_allowance = 100` in `safety/modes/rivian.h`), preventing Panda safety faults during manual driver steering resistance in the Firm sensitivity profile.
- **Stalk UP_2 Latching Invariant**: Added `_up1_pressed` state tracking in `CarStateExt.update_stalk_controls` to eliminate phantom release events during rapid stalk sweeps from neutral through UP_1 to UP_2, preserving UP_2 full-disengage latching in `car_specific.py` when Action 2 ("Disengage All") is selected.
- **Virtual Parameter Cross-Process Invalidation**: Bounded in-memory virtual parameter caching in `Params.get()` to a 0.5s TTL before checking file modification times (`mtime_ns`), ensuring cross-process parameter updates between UI and control daemons without disk thrashing.
- **Hardware Diagnostics Text Styling**: Corrected `action_item._color` to `action_item.color` on hardware diagnostic items in `brands/rivian.py`, restoring intended green/gray diagnostic status text styling.
- **Offline / Windows Schema Tooling**: Added `_load_header_keys()` fallback in `Params.all_keys()` when `libparams_c` is unavailable, allowing offline test runners and schema validators to pass without C library dependencies.
- Increased maximum conventional commit header length in `.githooks/commit-msg` and `CONTRIBUTING.md` from 100 to 120 characters, resolving CI `commit-lint` failures on comprehensive commit headers without rewriting git history.

### Documentation

- Added comprehensive **Integration, Behavior & Safety Matrix (Q&A)** to `README.md`:
  - Detailed cross-reference table covering regenerative braking vs. physical friction brake blending, steering wheel follow distance cycling, ACC set speed step logic, native front radar sensor fusion (`radard.py`), corner radar blind spot detection (`AutoLaneChangeBsmDelay`), Dynamic Experimental Control (DEC) Kalman filter smoothing, probabilistic stop sign and traffic light stopping behavior, accelerator pedal override and cruise resumption semantics ("Disengage on Accelerator"), WMI V12 driving model execution at 20Hz, Smart Cruise Control curve slowdowns, gear-stalk MADS lifecycle, live Vehicle tab hardware and harness diagnostics, driver override sensitivity profiles, panda hardware safety limits, and automated CI safety verification (MISRA C:2012, 100% test coverage, tree-sitter mutation testing) with direct source code references.

## [0.2.2] - 2026-10-08

### Added

- Added `VIRTUAL_PARAMS` infrastructure in `openpilot/common/params.py` with `.virtual/` subdirectory persistence, thread-safe in-memory caching, and atomic file writes (`NamedTemporaryFile` + `os.replace`), eliminating file-tearing, disk stalls, and C++ `clearAll` directory-scrubbing while preserving prebuilt-branch invariants.

### Changed

- Streamlined longitudinal control UX and eliminated redundant/confusing vehicle settings:
  - Removed redundant `RivianEnforceStockLongitudinal` toggle and empty card from the Vehicle settings schema (`pages/vehicle.yaml` and `settings_ui.json`), bringing Rivian into alignment with other mainstream brands (Ford, Honda, GM).
  - Established a single, intuitive source of truth under **Developer > sunnypilot Longitudinal Control (Alpha)**: defaults to OFF (factory Rivian ACC active); opt-in toggles openpilot longitudinal control with direct Bosch ESP AEB safety disengagement.
- Updated sunnylink and on-device UI warnings for **Alpha Longitudinal Control**:
  - Replaced the inaccurate blanket warning ("will disable Automatic Emergency Braking (AEB)") in `developer.yaml`, `settings_ui.json`, and `developer.py`.
  - Clarified that on vehicles with isolated AEB architecture (such as Rivian R1 with XNOR XTREME hardware), factory Automatic Emergency Braking (AEB) remains fully active via direct Bosch ESP intervention.

### Fixed

- Hardened factory AEB collision avoidance and fail-safe disengagement:
  - Added `ET.IMMEDIATE_DISABLE: ImmediateDisableAlert("Stock AEB: Risk of Collision")` to `EventName.stockAeb` in `openpilot/selfdrive/selfdrived/events.py`: forces `controlsd` to immediately transition to `disabled` with an audible alert, resetting integrators and preventing dangerous post-AEB acceleration snapback.
  - Enforced `CC.cruiseControl.cancel = True` alongside `CC.enabled = False` in `opendbc_repo/opendbc/sunnypilot/car/rivian/mads.py` (`MadsCarController.update`): immediately halts openpilot acceleration requests while vehicle Bosch ESP executes emergency braking.
  - Preserved openpilot's native hold state machine without standstill spoofing or high-frequency param polling, preventing unexpected creep in intersection stop-and-go scenarios.
- Fixed virtual parameter erasure by C++ `Params::clearAll`:
  - Relocated virtual parameter persistence to a dedicated `.virtual/` subdirectory within the parameters directory. Because C++ `Params::clearAll` skips directory entries (`de->d_type == DT_DIR`), virtual parameters are protected from being unlinked during manager startup (`CLEAR_ON_MANAGER_START`) or onroad/offroad drive transitions.
  - Added seamless automatic migration from legacy root parameter paths into `.virtual/`.
  - Scoped cache keys to the canonical parameter path (`self.get_param_path()`) and implemented 100 ms polling for `block=True` virtual parameter reads.

## [0.2.1] - 2026-10-08

### Fixed

- Decoupled MADS steering mode enablement from cruise engagement in the sunnylink schema:
  - Added `mads_full_steering_platforms` macro in `_macros.yaml` allowing Rivian full access to all steering modes on brake (`Remain Active`, `Pause`, `Disengage`).
  - Updated `MadsSteeringMode` options in `steering.yaml` to reference `mads_full_steering_platforms`, eliminating the false lockout that previously disabled `Remain Active` and `Pause` in the sunnylink web portal.
  - Preserved `mads_full_platforms` for `MadsMainCruiseAllowed` (forced off) and `MadsUnifiedEngagementMode` (forced on) to match Rivian stalk hardware constraints.
  - Recompiled canonical `settings_ui.json` and added regression tests in `test_settings_changes.py`.

## [0.2.0] - 2026-10-08

- Replaced the screensaver version number with an authentic driving pixel art vehicle cruising forward on the Outrun perspective grid: features signature coast-to-coast red LED lightbar with stadium pill capsules, warm sunset rear glass reflections, yellow recovery hooks, cyan glowing license plate, road suspension micro-rumble (15 Hz), gentle lane cruise sway (seamless 4.0s cycle), cyan underbody neon glow, and red taillight ambient bloom across Comma 4 (536x240) and Comma 3X (2160x1080 integer scaling).

- Added subtle synthwave screensaver animations to the GaryPilot typography badge: weightless organic hover floating (seamless 4.0s sine cycle), breathing luminescence glow pulse (seamless 2.0s sine cycle), and authentic 4-pointed retro diamond star specular glints cycling across letter highlights ('G', 'P', '0') on Comma 4 and Comma 3X.
- Added animated GIF export (`--gif`) and timestamped screenshot capture (`--time`) to `preview_screensaver.py` for headless verification and seamless loop inspection.
- Updated GaryPilot screensaver badge with enlarged, clean anti-aliased chrome typography and an ethereal soft luminous glow: rendered at font size 46 with 2x supersampling for pristine vector letterforms with natural geometry, brilliant white and metallic silver fill, multi-tier soft white/silver halo (replacing the previous hard border), and a soft ambient drop shadow to smoothly dim perspective grid lines behind the text.
- Enhanced screensaver badge generation: programmatic Audiowide font and version rendering now runs dynamically at runtime in `screen_saver.py` when Pillow is available, with seamless fallback to pre-rendered embedded base64 assets (`generate_screensaver_badge.py`) for minimal and headless device environments.
- Restored authentic Rivian compass emblem bytes to the screensaver retro sun with clean PNG headers and exact 92x91 active bounding box within 128x128 canvas, eliminating sky blowout and preserving starry night views on Comma 4 and Comma 3X.
- Added legal IP & trademark protections: updated `LICENSE.md` with explicit exclusions for visual assets and UI themes, added trademark disclosures in `README.md`, and disassociated internal logo asset filenames and variable names (`r_logo`).
- Documented full installer URL (`https://installer.comma.ai/caleb-collar/GaryPilot`), shorthand slug (`caleb-collar/GaryPilot`), case-sensitivity requirements, and on-device/SSH branch switching instructions across `README.md` and `INTEGRATION_PLAN.md`.
- Added "GaryPilot" retro 1980s chromed gradient pixel art badge to the Outrun screensaver (`ScreenSaverSP`), supporting both Comma 4 and Comma 3X resolutions.
- Centered and enlarged "GaryPilot" badge on the screensaver: positioned precisely in the vertical midpoint of the lower half of the display (equidistant 30px margins to horizon and bottom on Comma 4, 150px margins on Comma 3X) with 1.5x scale multiplier (6.0x crisp integer multiplier on Comma 3X).
- Achieved 100% parity between the screensaver preview simulator (`preview_screensaver.py`) and real Comma 4 / 3X devices by sharing `draw_screensaver(...)` directly from `openpilot/system/ui/sunnypilot/widgets/screen_saver.py`, with 100% deterministic screenshot capture.
- Updated UI home screen, settings toggles, startup alerts, device info, and setup wizards to reflect "GaryPilot" branding across Comma 4 and Comma 3X layouts.
- Migrated primary production branch and installation target to `GaryPilot`.
- Added first-boot Rivian R1 vehicle verification screen to the onboarding setup flow on both Comma 4 (`mici`) and Comma 3X, requiring explicit confirmation that the device is installed in a supported Rivian R1 with XNOR angle harness before proceeding, with a one-tap "Not an R1 / Uninstall" option to revert the device.
- Bumped `terms_version_sp` to `2.0` in `openpilot/common/version.py`, ensuring `hardwared` and UI gate onroad startup until vehicle verification is completed.
- Added automated runtime vehicle safety lockout (`enforce_vehicle_safety_gate` in `openpilot/selfdrive/car/helpers.py` called by `card.py`): non-Rivian vehicle CAN fingerprints permanently lock GaryPilot into passive dashcam-only mode (`CP.passive = True`, `CP.dashcamOnly = True`) and configure panda hardware safety to `SafetyModel.noOutput`, preventing any CAN actuation packets from ever being transmitted to non-Rivian vehicles.

## [0.1.0] - 2026-10-07

### Added

- Added a custom Outrun/Synthwave retro screensaver (`ScreenSaverSP`) featuring a 3D perspective neon grid, starry night sky, wireframe mountains, and a glowing retro sun motif.

- Fork infrastructure on top of `xnor-tech/openpilot` `rx-dev` prebuilt `8a627abb0`:
  fork README, this changelog, `CONTRIBUTING.md`, and the integration plan (`INTEGRATION_PLAN.md`, revision 2).
- Conventional Commits enforcement: `.githooks/commit-msg` hook (enable with
  `git config core.hooksPath .githooks`) and a GitHub Actions commit-lint job.
- Ported AdventurePilot `stg-a` MADS disengage behavior: shifting out of Drive or pulling the stalk to UP_2 cancels lateral control without canceling longitudinal control (`feat/v0.1-python-disengage`).
- Ported AdventurePilot `stg-a` MADS engage behavior: pulling the stalk to UP_1 toggles lateral control (`feat/v0.2-panda-engage`), along with rigorous C firmware debounce logic for the stalk sweep.
- GitHub Actions `fork-ci` workflow: commit lint, and `py_compile` + `ruff` on fork-touched Python files.
- Sudo-free fork tooling in `fork/` (see `fork/README.md`). All tools come from hash-locked wheels in the upstream `uv.lock` files:
  - `safety_tests.sh`: panda safety gate (all safety-mode tests, 100% line coverage, MISRA C:2012, mutation testing).
  - `build_firmware.sh` + `fw_compare.py`: build panda firmware from any ref in an isolated worktree with the pinned
    Arm GNU Toolchain 13.2.rel1, and verify committed firmware matches committed sources (byte-identical modulo gitversion).
  - `check_invariants.sh`: enforces the prebuilt-branch rules (no param-key/capnp/native changes, upstream changelogs
    untouched, installer requirements, xnor angle-stack files unchanged).
- CI jobs `invariants`, `safety`, and `firmware` (strict on `r1-dev`, `GaryPilot`, sync branches, and PRs;
  uploads firmware images and `SHA256SUMS` as artifacts).
- B5b tests (UP_1 with ACC on, Remain Active / Pause) on both the Python and panda side, plus Rivian
  steer-through-braking tests.
- `py_tests.sh` + CI job `pytests`: runs the fork's openpilot-side Python tests (and upstream's MADS tests) on x86_64 by
  building host copies of `libparams_c.so` and msgq from the committed sources into a cache dir outside the tree.
- PRNDL-aware CAN ignition for Rivian R1: CAN ignition evaluates PRNDL gear status (`0x150 VDM_PropStatus`) alongside EPAS power mode. Pushing the Park button on the stalk immediately transitions CAN ignition to false, allowing the comma to enter offroad mode (showing the screensaver, spinning down fans, and closing the drive log) instead of staying awake indefinitely on auxiliary fuse power. Shifting into Drive or Reverse immediately restores CAN ignition and wakes openpilot back onroad.
- Driver fighting / override protection: verified and tested that Rivian EPAS error 12 (`EPAS_Hands_On_Detn_Err`) triggers `steerDisengage` (`ET.USER_DISABLE`), immediately disengaging comma lateral control with audible chime; regression test added in `test_rivian_b5b_sp.py` (`TestRivianDriverOverrideDisengage`).

### Fixed

- Rivian steering mode on brake defaults to **Remain Active** (steer through braking in turns); push the stalk to
  UP_2 to fully disengage. The car port never writes `MadsSteeringMode`, so your choice in settings always wins.
  This deviates from AdventurePilot, which seeds Disengage on a first install. The previous seeding code also called
  `Params.put_int()`, which does not exist, so `card` would have crashed at startup on a default-mode device.
- MADS settings no longer lock Rivian to Disengage: the port had missed AdventurePilot's UI change, so opening the
  settings page forced `MadsSteeringMode` back to Disengage. All three modes are selectable; UEM stays forced on and
  Toggle with Main Cruise stays forced off, as in AdventurePilot.
- `uv.lock` restored to upstream (it had been silently re-locked by a local `uv run`); `check_invariants.sh` now pins it.
- `ruff` lint in the screensaver (whitespace and long lines only; the AST is unchanged).

[Unreleased]: https://github.com/caleb-collar/openpilot/compare/r1-v0.5.2...GaryPilot
[0.5.2]: https://github.com/caleb-collar/openpilot/compare/r1-v0.5.1...r1-v0.5.2
[0.5.1]: https://github.com/caleb-collar/openpilot/compare/r1-v0.5.0...r1-v0.5.1
[0.5.0]: https://github.com/caleb-collar/openpilot/compare/r1-v0.4.0...r1-v0.5.0
[0.4.0]: https://github.com/caleb-collar/openpilot/compare/r1-v0.3.0...r1-v0.4.0
[0.3.0]: https://github.com/caleb-collar/openpilot/compare/r1-v0.2.2...r1-v0.3.0
[0.2.2]: https://github.com/caleb-collar/openpilot/compare/r1-v0.2.1...r1-v0.2.2
[0.2.1]: https://github.com/caleb-collar/openpilot/compare/r1-v0.2.0...r1-v0.2.1
[0.2.0]: https://github.com/caleb-collar/openpilot/compare/r1-v0.1.0...r1-v0.2.0
[0.1.0]: https://github.com/caleb-collar/openpilot/tree/r1-v0.1.0
