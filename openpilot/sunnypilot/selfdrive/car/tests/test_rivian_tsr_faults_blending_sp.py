#!/usr/bin/env python3
"""Tests for Rivian factory camera TSR, severe steering/chassis fault refusal,
and regen/brake-blending longitudinal shaping."""
from __future__ import annotations

import json
import unittest
from pathlib import Path
from types import SimpleNamespace

from opendbc.car import Bus, structs
from opendbc.car.common.conversions import Conversions as CV
from opendbc.car.rivian.carcontroller import CarController
from opendbc.car.rivian.carstate import CarState
from opendbc.car.rivian.ext_controller import EAC_RECOVER_FRAMES, ExternalController
from opendbc.car.rivian.interface import CarInterface
from opendbc.car.rivian.longitudinal_ext import (
  DTC_SOFT_DECEL_CAP,
  MAX_DECEL_JERK_BLEND,
  MAX_RELEASE_JERK_BLEND,
  URGENT_DECEL_THRESHOLD,
  RivianLongitudinalBlender,
)
from opendbc.car.rivian.values import (
  CAR,
  CarControllerParams,
  EPAS_EAC_ERROR_NAMES,
  RivianFlags,
  SEVERE_EAC_PERSIST_FRAMES,
  SEVERE_EPAS_EAC_ERROR_CODES,
)
from opendbc.sunnypilot.car.rivian.values import RivianFlagsSP
from openpilot.cereal import custom, log
from openpilot.common.params import Params
from openpilot.selfdrive.selfdrived.events import Events
from openpilot.selfdrive.selfdrived.state import StateMachine as SelfdriveStateMachine
from openpilot.sunnypilot.mads.mads import ModularAssistiveDrivingSystem
from openpilot.sunnypilot.selfdrive.car.car_specific import CarSpecificEventsSP
from openpilot.sunnypilot.selfdrive.selfdrived.events import EventsSP

EventName = log.OnroadEvent.EventName
EventNameSP = custom.OnroadEventSP.EventName
MadsState = custom.ModularAssistiveDrivingSystem.ModularAssistiveDrivingSystemState


def _make_base_parsers(overrides: dict | None = None):
  pt_vl = {
    "ESP_Status": {
      "ESP_Vehicle_Speed": 50.0,
      "ESP_Partial_Mode": 0,
      "ESP_FaultLamp_ABS": 0,
      "ESP_FaultLamp_VDC": 0,
      "ESP_FaultLamp_EBD": 0,
      "ESP_Esp_Active": 0,
      "ESP_Abs_Active": 0,
      "ESP_Tsm_Active": 0,
      "ESP_Dtc_Active": 0,
      "ESP_BrkTrq": 0.0,
      "ESP_Lfc_Active": 0,
    },
    "VDM_PropStatus": {
      "VDM_AcceleratorPedalPosition": 0.0,
      "VDM_Prndl_Status": 4,
    },
    "iBESP2": {"iBESP2_BrakePedalApplied": 0},
    "EPAS_AdasStatus": {
      "EPAS_InternalSas": 0.0,
      "EPAS_SteeringAngleSpeed": 0.0,
      "EPAS_EacStatus": 1,
      "EPAS_EacErrorCode": 0,
      "EPAS_InternalSasQ": 0,
    },
    "EPAS_SystemStatus": {
      "EPAS_TorsionBarTorque": 0.0,
      "EPAS_HandsOnLevel": 0,
      "EPAS_SteeringFault": 0,
      "EPAS_SteeringReduced": 0,
      "H_CAN_EPSS_ToiFlt": 0,
      "EPAS_StcFault": 0,
    },
    "VDM_AdasSts": {
      "VDM_AdasVehicleHoldStatus": 0,
      "VDM_AdasFaultStatus": 0,
      "VDM_UserAdasRequest": 0,
      "VDM_AdasStatus_Counter": 0,
      "VDM_AdasDecelLimit": 5.0,
      "VDM_AdasDriverAccelPriorityStatus": 0,
      "VDM_AdasAccelLimit": 3.0,
      "VDM_AdasDriverModeStatus": 0,
      "VDM_AdasUnkown1": 0,
      "VDM_AdasInterfaceStatus": 1,
    },
    "RCM_Status": {
      "RCM_Status_IND_WARN_BELT_DRIVER": 0,
      "RCM_Status_DETECT_CRUSH": 0,
    },
    "SCCM_WheelTouch": {
      "SCCM_WheelTouch_Counter": 0,
      "SCCM_WheelTouch_HandsOn": 0,
      "SCCM_WheelTouch_Calibration": 100,
      "SCCM_WheelTouch_CapacitiveValue": 50,
      "SCCM_WheelTouch_ResistiveValue": 0,
    },
    "EPASP_Status": {"EPAS_Ecu1EacSts": 1, "EPAS_Ecu1State": 6},
    "EPASS_Status": {"EPAS_Ecu2EacSts": 1, "EPASS_Ecu2State": 6},
    "SAS_Status": {"SAS_Status_Calibrated": 1, "SAS_StatusQ": 3},
    "ESP_EpbStatus": {"ESP_EpbStatus": 0, "ESP_EpbServiceMode": 0},
    "ESPiB3": {"ESPiB3_ForceBlendingActive": 0, "ESPiB3_pForceBlendingMC": 0.0},
    "VDM_Torque_Front": {
      "VDM_OutputTorqueFront": 0.0,
      "VDM_OutputTorqueFrontQ": 1,
      "VDM_Torque_Front_Min": -400.0,
      "VDM_Torque_Front_MinQ": 1,
    },
    "VDM_Torque_Rear": {
      "VDM_OutputTorqueRear": 0.0,
      "VDM_OutputTorqueRearQ": 1,
      "VDM_Torque_Rear_Min": -400.0,
      "VDM_Torque_Rear_MinQ": 1,
    },
  }
  adas_vl = {
    "Cluster": {"Cluster_Unit": 1, "Cluster_VehicleSpeed": 31.0},
    "IndicatorLights": {
      "RearDriverDoor": 2,
      "FrontPassengerDoor": 2,
      "DriverDoor": 2,
      "RearPassengerDoor": 2,
      "TurnLightLeft": 0,
      "TurnLightRight": 0,
    },
    "ACM_tsrCmd": {"ACM_tsrStatus": 0, "ACM_tsrSpdDisClsMain": 0},
  }
  cam_vl = {
    "ACM_Status": {"ACM_FeatureStatus": 0, "ACM_FaultStatus": 0},
    "ACM_AebRequest": {"ACM_EnableRequest": 0, "ACM_WarnLevel": 0},
    "ACM_lkaHbaCmd": {
      "ACM_hbaSysState": 0,
      "ACM_hbaLamp": 0,
      "ACM_hbaOnOffState": 0,
      "ACM_slifOnOffState": 0,
    },
  }
  loopback_vl_all = {"ACM_longitudinalRequest": {"ACM_longitudinalRequest_Counter": []}}

  if overrides:
    for bus_key, msgs in overrides.items():
      target = {Bus.pt: pt_vl, Bus.adas: adas_vl, Bus.cam: cam_vl}[bus_key]
      for msg_name, sigs in msgs.items():
        target[msg_name].update(sigs)

  vdm_all = {k: [v] for k, v in pt_vl["VDM_AdasSts"].items()}
  cp_pt = SimpleNamespace(vl=pt_vl, vl_all={"VDM_AdasSts": vdm_all})
  cp_adas = SimpleNamespace(vl=adas_vl)
  cp_cam = SimpleNamespace(vl=cam_vl)
  cp_loopback = SimpleNamespace(vl_all=loopback_vl_all)
  return {Bus.pt: cp_pt, Bus.adas: cp_adas, Bus.cam: cp_cam, Bus.loopback: cp_loopback}


class TestRivianFingerprintFlags(unittest.TestCase):
  def test_optional_can_flags_detected_from_fingerprint(self):
    fp = {
      0: {0x321: 7, 0x040: 8, 0x350: 4, 0x360: 4, 0x32B: 8, 0x38D: 7, 0x211: 8, 0x212: 8},
      1: {0x1310: 8, 0x131A: 7, 0x370: 8},
      2: {},
    }
    cp = CarInterface.get_params(CAR.RIVIAN_R1, fp, [], alpha_long=True, is_release=False, docs=False)
    cp_sp = CarInterface.get_params_sp(cp, CAR.RIVIAN_R1, fp, [], alpha_long=True, is_release_sp=False, docs=False)
    expected = (
      RivianFlagsSP.LONGITUDINAL_HARNESS_UPGRADE |
      RivianFlagsSP.HAS_TSR |
      RivianFlagsSP.HAS_SAS_STATUS |
      RivianFlagsSP.HAS_EPAS_DUAL_ECU |
      RivianFlagsSP.HAS_EPB_STATUS |
      RivianFlagsSP.HAS_BRAKE_BLENDING |
      RivianFlagsSP.HAS_VDM_TORQUE
    )
    self.assertEqual(cp_sp.flags & expected, expected)

  def test_tsr_on_bus_cam_does_not_set_has_tsr(self):
    fp = {0: {0x321: 7}, 1: {0x1310: 8}, 2: {0x370: 8}}
    cp = CarInterface.get_params(CAR.RIVIAN_R1, fp, [], alpha_long=False, is_release=False, docs=False)
    cp_sp = CarInterface.get_params_sp(cp, CAR.RIVIAN_R1, fp, [], alpha_long=False, is_release_sp=False, docs=False)
    self.assertFalse(bool(cp_sp.flags & RivianFlagsSP.HAS_TSR))

  def test_optional_flags_absent_when_not_in_fingerprint(self):
    fp = {0: {0x321: 7}, 1: {0x1310: 8}, 2: {}}
    cp = CarInterface.get_params(CAR.RIVIAN_R1, fp, [], alpha_long=False, is_release=False, docs=False)
    cp_sp = CarInterface.get_params_sp(cp, CAR.RIVIAN_R1, fp, [], alpha_long=False, is_release_sp=False, docs=False)
    self.assertEqual(cp_sp.flags, 0)


class TestRivianFactoryCameraTSR(unittest.TestCase):
  def _make_cs(self, has_tsr: bool = True):
    cp = CarInterface.get_non_essential_params(CAR.RIVIAN_R1)
    cp_sp = structs.CarParamsSP()
    if has_tsr:
      cp_sp.flags |= RivianFlagsSP.HAS_TSR
    return CarState(cp, cp_sp)

  def test_tsr_mph_and_kph_conversion(self):
    cs = self._make_cs(has_tsr=True)
    # 65 MPH
    parsers = _make_base_parsers({
      Bus.adas: {
        "Cluster": {"Cluster_Unit": 1},
        "ACM_tsrCmd": {"ACM_tsrStatus": 0, "ACM_tsrSpdDisClsMain": 65},
      },
    })
    _, ret_sp = cs.update(parsers)
    self.assertAlmostEqual(ret_sp.speedLimit, 65.0 * CV.MPH_TO_MS, places=4)

    # 100 KPH
    parsers = _make_base_parsers({
      Bus.adas: {
        "Cluster": {"Cluster_Unit": 0},
        "ACM_tsrCmd": {"ACM_tsrStatus": 0, "ACM_tsrSpdDisClsMain": 100},
      },
    })
    _, ret_sp = cs.update(parsers)
    self.assertAlmostEqual(ret_sp.speedLimit, 100.0 * CV.KPH_TO_MS, places=4)

  def test_tsr_invalid_status_and_sentinels_return_zero(self):
    cs = self._make_cs(has_tsr=True)
    for status, raw in ((1, 65), (2, 65), (0, 0), (0, 253), (0, 254), (0, 255), (0, 150)):
      parsers = _make_base_parsers({
        Bus.adas: {
          "Cluster": {"Cluster_Unit": 1},
          "ACM_tsrCmd": {"ACM_tsrStatus": status, "ACM_tsrSpdDisClsMain": raw},
        },
      })
      _, ret_sp = cs.update(parsers)
      self.assertEqual(ret_sp.speedLimit, 0.0, f"Expected 0 for status={status}, raw={raw}")

  def test_tsr_disabled_when_flag_absent(self):
    cs = self._make_cs(has_tsr=False)
    parsers = _make_base_parsers({
      Bus.adas: {"ACM_tsrCmd": {"ACM_tsrStatus": 0, "ACM_tsrSpdDisClsMain": 55}},
    })
    _, ret_sp = cs.update(parsers)
    self.assertEqual(ret_sp.speedLimit, 0.0)

  def test_get_can_parsers_registers_tsr_on_bus_adas(self):
    cp = CarInterface.get_non_essential_params(CAR.RIVIAN_R1)
    cp_sp = structs.CarParamsSP()
    cp_sp.flags |= RivianFlagsSP.HAS_TSR
    parsers = CarState.get_can_parsers(cp, cp_sp)
    self.assertIn("ACM_tsrCmd", parsers[Bus.adas].vl)
    self.assertNotIn("ACM_tsrCmd", parsers[Bus.cam].vl)


class TestRivianSevereSteeringAndChassisFaults(unittest.TestCase):
  def _make_cs(self, flags_sp: int = 0, gen2: bool = False):
    cp = CarInterface.get_non_essential_params(CAR.RIVIAN_R1)
    if not gen2:
      cp.flags &= ~int(RivianFlags.GEN2)
    cp_sp = structs.CarParamsSP()
    cp_sp.flags = flags_sp
    return CarState(cp, cp_sp)

  def test_healthy_bus_has_no_faults(self):
    all_flags = (
      RivianFlagsSP.HAS_SAS_STATUS | RivianFlagsSP.HAS_EPAS_DUAL_ECU | RivianFlagsSP.HAS_EPB_STATUS
    )
    cs = self._make_cs(int(all_flags))
    ret, _ = cs.update(_make_base_parsers())
    self.assertFalse(ret.steerFaultPermanent)
    self.assertFalse(ret.steerFaultTemporary)
    self.assertFalse(ret.vehicleSensorsInvalid)
    self.assertFalse(ret.espDisabled)
    self.assertFalse(ret.espActive)
    self.assertFalse(ret.parkingBrake)
    self.assertFalse(ret.stockFcw)
    self.assertEqual(cs.steering_fault_reason, "")

  def test_severe_eac_error_codes_refuse_engagement(self):
    self.assertEqual(SEVERE_EPAS_EAC_ERROR_CODES, frozenset({4, 10, 13}))
    for code in sorted(SEVERE_EPAS_EAC_ERROR_CODES):
      # Immediate permanent fault when EAC is active
      cs = self._make_cs()
      parsers = _make_base_parsers({
        Bus.pt: {"EPAS_AdasStatus": {"EPAS_EacStatus": 2, "EPAS_EacErrorCode": code}},
      })
      ret, _ = cs.update(parsers)
      self.assertTrue(ret.steerFaultPermanent, f"Active severe EAC error {code} must set steerFaultPermanent")
      self.assertEqual(cs.steering_fault_reason, EPAS_EAC_ERROR_NAMES[code])

      # Brief inactive glitch does not latch permanent fault; sustained persistence does
      cs_inactive = self._make_cs()
      inactive_parsers = _make_base_parsers({
        Bus.pt: {"EPAS_AdasStatus": {"EPAS_EacStatus": 1, "EPAS_EacErrorCode": code}},
      })
      for _ in range(SEVERE_EAC_PERSIST_FRAMES - 1):
        ret, _ = cs_inactive.update(inactive_parsers)
        self.assertFalse(ret.steerFaultPermanent, f"Transient inactive EAC error {code} should not fault early")
      ret, _ = cs_inactive.update(inactive_parsers)
      self.assertTrue(ret.steerFaultPermanent, f"Persisted inactive EAC error {code} must set steerFaultPermanent")
      self.assertEqual(cs_inactive.steering_fault_reason, EPAS_EAC_ERROR_NAMES[code])
      # Clears when error code clears
      ret, _ = cs_inactive.update(_make_base_parsers())
      self.assertFalse(ret.steerFaultPermanent)

  def test_transient_eac_transport_codes_allow_torque_fallback(self):
    for code in (7, 8, 9):
      self.assertNotIn(code, SEVERE_EPAS_EAC_ERROR_CODES)
      cs = self._make_cs()
      # While EAC active: temporary fault only, never permanent
      ret, _ = cs.update(_make_base_parsers({
        Bus.pt: {"EPAS_AdasStatus": {"EPAS_EacStatus": 2, "EPAS_EacErrorCode": code}},
      }))
      self.assertFalse(ret.steerFaultPermanent, f"Transient transport code {code} must not set steerFaultPermanent")
      self.assertTrue(ret.steerFaultTemporary, f"Active transport code {code} should set steerFaultTemporary")

      # Once EPAS drops out of active: neither permanent nor temporary so ExternalController can recover
      for inactive_status in (0, 1):
        ret, _ = cs.update(_make_base_parsers({
          Bus.pt: {"EPAS_AdasStatus": {"EPAS_EacStatus": inactive_status, "EPAS_EacErrorCode": code}},
        }))
        self.assertFalse(ret.steerFaultPermanent)
        self.assertFalse(ret.steerFaultTemporary)

    # Verify ExternalController cleanly falls back to cooperative torque after EAC_RECOVER_FRAMES
    erc = ExternalController()
    actuators = structs.CarControl.Actuators.new_message()
    cs = self._make_cs()
    # Engage while EPAS is ready (eac_status == 1), then transition to active angle (eac_status == 2)
    ret, _ = cs.update(_make_base_parsers({
      Bus.pt: {"EPAS_AdasStatus": {"EPAS_EacStatus": 1, "EPAS_EacErrorCode": 0}},
    }))
    cs.out = ret
    erc.update(cs, True, actuators)
    self.assertFalse(erc.torque_active)

    ret, _ = cs.update(_make_base_parsers({
      Bus.pt: {"EPAS_AdasStatus": {"EPAS_EacStatus": 2, "EPAS_EacErrorCode": 0}},
    }))
    cs.out = ret
    erc.update(cs, True, actuators)
    self.assertFalse(erc.torque_active)

    # Single skipped counter causes EPAS to drop EAC with error 7
    drop_parsers = _make_base_parsers({
      Bus.pt: {"EPAS_AdasStatus": {"EPAS_EacStatus": 0, "EPAS_EacErrorCode": 7}},
    })
    for _ in range(EAC_RECOVER_FRAMES + 1):
      ret, _ = cs.update(drop_parsers)
      cs.out = ret
      self.assertFalse(ret.steerFaultPermanent)
      erc.update(cs, True, actuators)
    self.assertTrue(erc.torque_active)

  def test_hands_on_override_code_12_is_not_permanent_fault(self):
    cs = self._make_cs()
    parsers = _make_base_parsers({
      Bus.pt: {"EPAS_AdasStatus": {"EPAS_EacStatus": 2, "EPAS_EacErrorCode": 12}},
    })
    ret, _ = cs.update(parsers)
    self.assertFalse(ret.steerFaultPermanent)
    self.assertTrue(ret.steeringDisengage)

  def test_epas_hardware_and_sensor_faults(self):
    cases = [
      ("EPAS_SteeringFault", {Bus.pt: {"EPAS_SystemStatus": {"EPAS_SteeringFault": 1}}}, "steerFaultPermanent"),
      ("EPAS_SteeringReduced", {Bus.pt: {"EPAS_SystemStatus": {"EPAS_SteeringReduced": 1}}}, "steerFaultPermanent"),
      ("H_CAN_EPSS_ToiFlt", {Bus.pt: {"EPAS_SystemStatus": {"H_CAN_EPSS_ToiFlt": 1}}}, "steerFaultPermanent"),
      ("EPAS_StcFault", {Bus.pt: {"EPAS_SystemStatus": {"EPAS_StcFault": 1}}}, "steerFaultPermanent"),
      ("EPAS_InternalSasQ", {Bus.pt: {"EPAS_AdasStatus": {"EPAS_InternalSasQ": 1}}}, "vehicleSensorsInvalid"),
      ("EPAS_DualEcu1", {Bus.pt: {"EPASP_Status": {"EPAS_Ecu1EacSts": 3}}}, "steerFaultPermanent"),
      ("EPAS_DualEcu2", {Bus.pt: {"EPASS_Status": {"EPASS_Ecu2State": 5}}}, "steerFaultPermanent"),
      ("SAS_Uncalibrated", {Bus.pt: {"SAS_Status": {"SAS_Status_Calibrated": 0}}}, "vehicleSensorsInvalid"),
      ("SAS_OutOfSpec", {Bus.pt: {"SAS_Status": {"SAS_StatusQ": 2}}}, "vehicleSensorsInvalid"),
      ("RCM_Crush", {Bus.pt: {"RCM_Status": {"RCM_Status_DETECT_CRUSH": 1}}}, "steerFaultPermanent"),
      ("ESC_Off", {Bus.pt: {"ESP_Status": {"ESP_Partial_Mode": 2}}}, "espDisabled"),
      ("ESP_FaultLamp_ABS", {Bus.pt: {"ESP_Status": {"ESP_FaultLamp_ABS": 1}}}, "espDisabled"),
      ("ESP_Active", {Bus.pt: {"ESP_Status": {"ESP_Esp_Active": 1}}}, "espActive"),
      ("ESP_Tsm_Active", {Bus.pt: {"ESP_Status": {"ESP_Tsm_Active": 1}}}, "espActive"),
      ("EPB_Applied", {Bus.pt: {"ESP_EpbStatus": {"ESP_EpbStatus": 1}}}, "parkingBrake"),
      ("ACM_FCW", {Bus.cam: {"ACM_AebRequest": {"ACM_WarnLevel": 2}}}, "stockFcw"),
    ]
    all_flags = int(
      RivianFlagsSP.HAS_SAS_STATUS | RivianFlagsSP.HAS_EPAS_DUAL_ECU | RivianFlagsSP.HAS_EPB_STATUS
    )
    for label, ov, attr in cases:
      cs = self._make_cs(all_flags)
      ret, _ = cs.update(_make_base_parsers(ov))
      self.assertTrue(getattr(ret, attr), f"{label} did not set {attr}")

  def test_car_specific_blocks_mads_and_pcm_on_severe_steering_fault(self):
    cp = structs.CarParams.new_message()
    cp.brand = "rivian"
    cse = CarSpecificEventsSP(cp, structs.CarParamsSP())

    for field in ("steerFaultPermanent", "vehicleSensorsInvalid", "espActive", "espDisabled"):
      cs = structs.CarState.new_message()
      cs.gearShifter = structs.CarState.GearShifter.drive
      setattr(cs, field, True)
      events = Events()
      events.add(EventName.pcmEnable)
      events_sp = cse.update(cs, events)
      self.assertTrue(events_sp.has(EventNameSP.lkasDisable), f"{field} must emit lkasDisable")
      self.assertFalse(events.has(EventName.pcmEnable), f"{field} must suppress pcmEnable")

  def test_mads_only_disables_on_esp_active_and_disabled(self):
    for field, ev_name in (("espActive", EventName.espActive), ("espDisabled", EventName.espDisabled)):
      cp = CarInterface.get_non_essential_params(CAR.RIVIAN_R1)
      cp.passive = False
      cp_sp = structs.CarParamsSP()
      params = Params()
      params.put_bool("Mads", True)

      selfdrive = SimpleNamespace(
        CP=cp,
        CP_SP=cp_sp,
        params=params,
        enabled=False,
        initialized=True,
        events=Events(),
        events_sp=EventsSP(),
        state_machine=SelfdriveStateMachine(),
        CS_prev=structs.CarState.new_message(),
        sm={"pandaStates": []},
      )
      mads = ModularAssistiveDrivingSystem(selfdrive)
      mads.enabled_toggle = True
      mads.state_machine.state = MadsState.enabled
      mads.enabled = True
      mads.active = True

      cse = CarSpecificEventsSP(cp, cp_sp)
      cs = structs.CarState.new_message()
      cs.gearShifter = structs.CarState.GearShifter.drive
      cs.cruiseState.available = True
      setattr(cs, field, True)

      selfdrive.events.add(ev_name)
      events_sp = cse.update(cs, selfdrive.events)
      selfdrive.events_sp.add_from_msg(events_sp.to_msg())
      mads.update(cs)

      self.assertEqual(mads.state_machine.state, MadsState.disabled, f"MADS-only must disable on {field}")
      self.assertFalse(mads.enabled)
      self.assertFalse(mads.active)


class TestRivianRegenAndBrakeBlending(unittest.TestCase):
  def test_urgent_braking_never_attenuated(self):
    blender = RivianLongitudinalBlender()
    blender.reset(0.0)
    # Even with force blending active, DTC active, and regen saturated, urgent decel passes straight through
    out = blender.update(
      accel_cmd=URGENT_DECEL_THRESHOLD,
      long_enabled=True,
      blending_state=2,
      esp_brake_torque=-500.0,
      dtc_active=True,
      regen_saturated=True,
      enabled=True,
    )
    self.assertAlmostEqual(out, URGENT_DECEL_THRESHOLD, places=5)
    out_hard = blender.update(-3.2, True, 2, -2000.0, True, True, True)
    self.assertAlmostEqual(out_hard, -3.2, places=5)

  def test_blending_smooths_comfort_decel_and_release(self):
    blender = RivianLongitudinalBlender()
    blender.reset(0.0)
    out1 = blender.update(-0.8, True, blending_state=2, esp_brake_torque=-120.0, dtc_active=False, regen_saturated=False)
    self.assertAlmostEqual(out1, -MAX_DECEL_JERK_BLEND * 0.01, places=5)
    # Release upward is also slew-limited smoothly
    out2 = blender.update(0.5, True, blending_state=1, esp_brake_torque=-80.0, dtc_active=False, regen_saturated=False)
    self.assertAlmostEqual(out2, out1 + MAX_RELEASE_JERK_BLEND * 0.01, places=5)

  def test_dtc_slip_cushions_mild_regen(self):
    blender = RivianLongitudinalBlender()
    blender.reset(-0.4)
    out = blender.update(-0.9, True, blending_state=0, esp_brake_torque=0.0, dtc_active=True, regen_saturated=False)
    self.assertAlmostEqual(out, DTC_SOFT_DECEL_CAP, places=5)

  def test_disabled_or_inactive_passes_through_unmodified(self):
    blender = RivianLongitudinalBlender()
    blender.reset(0.0)
    self.assertAlmostEqual(blender.update(-0.9, True, 2, -300.0, True, True, enabled=False), -0.9, places=5)
    self.assertAlmostEqual(blender.update(-0.9, False, 2, -300.0, True, True, enabled=True), -0.9, places=5)
    # Strictly clipped to Panda safety bounds
    self.assertAlmostEqual(blender.update(-5.0, True, 0, 0.0, False, False), CarControllerParams.ACCEL_MIN, places=5)
    self.assertAlmostEqual(blender.update(4.0, True, 0, 0.0, False, False), CarControllerParams.ACCEL_MAX, places=5)

  def test_post_urgent_braking_release_does_not_trap_brakes(self):
    # Direct transition from urgent braking (-3.5) to release/accel (+0.5) must release immediately
    blender = RivianLongitudinalBlender()
    blender.reset(0.0)
    self.assertAlmostEqual(
      blender.update(-3.5, True, blending_state=2, esp_brake_torque=-800.0, dtc_active=False, regen_saturated=False),
      -3.5,
      places=5,
    )
    out_release = blender.update(0.5, True, blending_state=2, esp_brake_torque=-800.0, dtc_active=False, regen_saturated=False)
    self.assertAlmostEqual(out_release, 0.5, places=5)

    # Easing from urgent braking (-3.5) to moderate comfort decel (-1.0) anchors upward slew at URGENT_DECEL_THRESHOLD
    blender.reset(0.0)
    blender.update(-3.5, True, blending_state=2, esp_brake_torque=-800.0, dtc_active=False, regen_saturated=False)
    out_ease = blender.update(-1.0, True, blending_state=2, esp_brake_torque=-800.0, dtc_active=False, regen_saturated=False)
    self.assertAlmostEqual(out_ease, URGENT_DECEL_THRESHOLD + MAX_RELEASE_JERK_BLEND * 0.01, places=5)

  def test_standstill_launch_bypasses_slew_dead_time(self):
    blender = RivianLongitudinalBlender()
    blender.reset(0.0)
    self.assertAlmostEqual(
      blender.update(-1.8, True, blending_state=2, esp_brake_torque=-1200.0, dtc_active=False, regen_saturated=False, standstill=True),
      -1.8,
      places=5,
    )
    out_launch = blender.update(
      0.4, True, blending_state=2, esp_brake_torque=-1200.0, dtc_active=False, regen_saturated=False, standstill=True
    )
    self.assertAlmostEqual(out_launch, 0.4, places=5)

  def test_carcontroller_updates_actuators_accel_and_bypasses_standstill_slew(self):
    flags = int(RivianFlagsSP.HAS_BRAKE_BLENDING | RivianFlagsSP.HAS_VDM_TORQUE)
    cp = CarInterface.get_non_essential_params(CAR.RIVIAN_R1)
    cp.openpilotLongitudinalControl = True
    cp_sp = structs.CarParamsSP()
    cp_sp.flags = flags
    cs = CarState(cp, cp_sp)
    cc = CarController({Bus.pt: "rivian_primary_actuator"}, cp, cp_sp)

    # Moving comfort blend: new_actuators.accel must match shaped accel, not raw actuators.accel
    ret, _ = cs.update(_make_base_parsers({
      Bus.pt: {
        "ESP_Status": {"ESP_Vehicle_Speed": 50.0, "ESP_BrkTrq": -120.0},
        "ESPiB3": {"ESPiB3_ForceBlendingActive": 2},
      },
      Bus.cam: {"ACM_Status": {"ACM_FeatureStatus": 1}},
    }))
    cs.out = ret
    cc_msg = structs.CarControl.new_message()
    cc_msg.enabled = True
    cc_msg.actuators.accel = -0.8
    cc_sp = structs.CarControlSP()
    new_actuators, _ = cc.update(cc_msg.as_reader(), cc_sp, cs, 0)
    self.assertAlmostEqual(new_actuators.accel, -MAX_DECEL_JERK_BLEND * 0.01, places=5)

    # Standstill hold (-1.8) -> launch (+0.4) with heavy hydraulic hold torque: immediate release, no dead-time
    ret_stop, _ = cs.update(_make_base_parsers({
      Bus.pt: {
        "ESP_Status": {"ESP_Vehicle_Speed": 0.0, "ESP_BrkTrq": -1000.0},
        "VDM_AdasSts": {"VDM_AdasVehicleHoldStatus": 1},
        "ESPiB3": {"ESPiB3_ForceBlendingActive": 2},
      },
      Bus.cam: {"ACM_Status": {"ACM_FeatureStatus": 1}},
    }))
    cs.out = ret_stop
    cc_msg.actuators.accel = -1.8
    act_hold, _ = cc.update(cc_msg.as_reader(), cc_sp, cs, 0)
    self.assertAlmostEqual(act_hold.accel, -1.8, places=5)

    cc_msg.actuators.accel = 0.4
    act_launch, _ = cc.update(cc_msg.as_reader(), cc_sp, cs, 0)
    self.assertAlmostEqual(act_launch.accel, 0.4, places=5)

  def test_carstate_populates_regen_saturation_and_carcontroller_wires_blender(self):
    flags = int(RivianFlagsSP.HAS_BRAKE_BLENDING | RivianFlagsSP.HAS_VDM_TORQUE)
    cp = CarInterface.get_non_essential_params(CAR.RIVIAN_R1)
    cp_sp = structs.CarParamsSP()
    cp_sp.flags = flags
    cs = CarState(cp, cp_sp)

    # Cold battery / high SoC: total regen limit only -100 Nm
    parsers = _make_base_parsers({
      Bus.pt: {
        "ESPiB3": {"ESPiB3_ForceBlendingActive": 2, "ESPiB3_pForceBlendingMC": 12.5},
        "VDM_Torque_Front": {"VDM_OutputTorqueFront": -45.0, "VDM_Torque_Front_Min": -50.0},
        "VDM_Torque_Rear": {"VDM_OutputTorqueRear": -45.0, "VDM_Torque_Rear_Min": -50.0},
      },
    })
    cs.update(parsers)
    self.assertEqual(cs.brake_blending_state, 2)
    self.assertAlmostEqual(cs.brake_blending_pressure, 12.5)
    self.assertAlmostEqual(cs.regen_torque_nm, -90.0)
    self.assertAlmostEqual(cs.regen_torque_limit_nm, -100.0)
    self.assertTrue(cs.regen_saturated)

    # Verify CarController instantiates long_blender
    dbc_names = {Bus.pt: "rivian_primary_actuator"}
    cc = CarController(dbc_names, cp, cp_sp)
    self.assertIsInstance(cc.long_blender, RivianLongitudinalBlender)

  def test_virtual_param_and_sunnylink_schema(self):
    params = Params()
    keys = {k.decode("utf-8") for k in params.all_keys()}
    self.assertIn("RivianRegenBlendingControl", keys)
    self.assertTrue(params.get_bool("RivianRegenBlendingControl"))

    schema_path = Path(__file__).resolve().parents[3] / "sunnylink" / "settings_ui.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    rivian_items = schema["vehicle_settings"]["rivian"]["items"]
    by_key = {item["key"]: item for item in rivian_items}
    self.assertIn("RivianRegenBlendingControl", by_key)
    # Regression: RivianSteerOverrideSensitivity must NOT require toyota_tss2
    sens_rules = by_key["RivianSteerOverrideSensitivity"].get("enablement", [])
    self.assertFalse(any(r.get("field") == "toyota_tss2" for r in sens_rules))


if __name__ == "__main__":
  unittest.main()
