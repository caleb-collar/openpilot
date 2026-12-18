import copy
from opendbc.can import CANParser
from opendbc.car import Bus, structs
from opendbc.car.interfaces import CarStateBase, V_CRUISE_MAX
from opendbc.car.rivian.values import (
  DBC, EPAS_EAC_ERROR_NAMES, GEAR_MAP, SEVERE_EAC_PERSIST_FRAMES, SEVERE_EPAS_EAC_ERROR_CODES, RivianFlags,
)
from opendbc.car.common.conversions import Conversions as CV
from opendbc.sunnypilot.car.rivian.carstate_ext import CarStateExt
from opendbc.sunnypilot.car.rivian.values import RivianFlagsSP

GearShifter = structs.CarState.GearShifter


class CarState(CarStateBase, CarStateExt):
  def __init__(self, CP, CP_SP):
    CarStateBase.__init__(self, CP, CP_SP)
    CarStateExt.__init__(self, CP, CP_SP)
    self.last_speed = V_CRUISE_MAX

    self.acm_lka_hba_cmd: dict | None = None
    self.sccm_wheel_touch: dict | None = None
    self.vdm_adas_status: list[dict] | None = None
    self.hands_on_level = 0
    self.eac_status = 0
    self.eac_error_code = 0
    self.long_cmd_rejected_counter = 0
    self.long_cmd_rejected_updated = False

    self.steering_fault_reason: str = ""
    self._severe_eac_error_frames: int = 0
    self.esp_dtc_active: bool = False
    self.esp_brake_torque: float = 0.0
    self.esp_lfc_active: bool = False
    self.brake_blending_state: int = 0
    self.brake_blending_pressure: float = 0.0
    self.regen_torque_nm: float = 0.0
    self.regen_torque_limit_nm: float | None = None
    self.regen_saturated: bool = False

  def update(self, can_parsers) -> tuple[structs.CarState, structs.CarStateSP]:
    cp = can_parsers[Bus.pt]
    cp_cam = can_parsers[Bus.cam]
    cp_adas = can_parsers[Bus.adas]
    ret = structs.CarState()
    ret_sp = structs.CarStateSP()

    # Vehicle speed
    ret.vEgoRaw = cp.vl["ESP_Status"]["ESP_Vehicle_Speed"] * CV.KPH_TO_MS
    ret.vEgo, ret.aEgo = self.update_speed_kf(ret.vEgoRaw)
    ret.standstill = abs(ret.vEgoRaw) < 0.01
    conversion = CV.KPH_TO_MS if cp_adas.vl["Cluster"]["Cluster_Unit"] == 0 else CV.MPH_TO_MS
    ret.vEgoCluster = cp_adas.vl["Cluster"]["Cluster_VehicleSpeed"] * conversion

    # Gas pedal
    ret.gasPressed = cp.vl["VDM_PropStatus"]["VDM_AcceleratorPedalPosition"] > 0

    # Brake pedal
    ret.brakePressed = cp.vl["iBESP2"]["iBESP2_BrakePedalApplied"] == 1

    # Steering wheel
    ret.steeringAngleDeg = cp.vl["EPAS_AdasStatus"]["EPAS_InternalSas"]
    ret.steeringRateDeg = cp.vl["EPAS_AdasStatus"]["EPAS_SteeringAngleSpeed"]
    ret.steeringTorque = cp.vl["EPAS_SystemStatus"]["EPAS_TorsionBarTorque"]
    threshold = getattr(self, "steer_driver_pressed_threshold", 1.0)
    ret.steeringPressed = self.update_steering_pressed(abs(ret.steeringTorque) > threshold, 5)

    eac_status = int(cp.vl["EPAS_AdasStatus"]["EPAS_EacStatus"])
    eac_error_code = int(cp.vl["EPAS_AdasStatus"]["EPAS_EacErrorCode"])
    epas_sys = cp.vl["EPAS_SystemStatus"]
    epas_steering_fault = epas_sys["EPAS_SteeringFault"] == 1
    epas_steering_reduced = epas_sys["EPAS_SteeringReduced"] == 1
    epas_toi_fault = epas_sys["H_CAN_EPSS_ToiFlt"] == 1
    epas_stc_fault = epas_sys["EPAS_StcFault"] == 1
    epas_sas_invalid = cp.vl["EPAS_AdasStatus"]["EPAS_InternalSasQ"] == 1

    ts_nanos = getattr(cp, "ts_nanos", None)
    epas_ecu1_fault = False
    epas_ecu2_fault = False
    if self.CP_SP.flags & RivianFlagsSP.HAS_EPAS_DUAL_ECU:
      ecu1_seen = ts_nanos is None or ts_nanos.get("EPASP_Status", {}).get("EPAS_Ecu1EacSts", 1) > 0
      ecu2_seen = ts_nanos is None or ts_nanos.get("EPASS_Status", {}).get("EPAS_Ecu2EacSts", 1) > 0
      if ecu1_seen:
        epas_ecu1_fault = (int(cp.vl["EPASP_Status"]["EPAS_Ecu1EacSts"]) == 3 or
                           int(cp.vl["EPASP_Status"]["EPAS_Ecu1State"]) == 5)
      if ecu2_seen:
        epas_ecu2_fault = (int(cp.vl["EPASS_Status"]["EPAS_Ecu2EacSts"]) == 3 or
                           int(cp.vl["EPASS_Status"]["EPASS_Ecu2State"]) == 5)

    sas_invalid = False
    if self.CP_SP.flags & RivianFlagsSP.HAS_SAS_STATUS:
      sas_seen = ts_nanos is None or ts_nanos.get("SAS_Status", {}).get("SAS_Status_Calibrated", 1) > 0
      if sas_seen:
        sas_invalid = (cp.vl["SAS_Status"]["SAS_Status_Calibrated"] == 0 or
                       int(cp.vl["SAS_Status"]["SAS_StatusQ"]) == 2)

    rcm_crush = (not (self.CP.flags & RivianFlags.GEN2) and
                 int(cp.vl["RCM_Status"]["RCM_Status_DETECT_CRUSH"]) == 1)

    if eac_error_code in SEVERE_EPAS_EAC_ERROR_CODES:
      self._severe_eac_error_frames += 1
    else:
      self._severe_eac_error_frames = 0

    severe_eac_error = (
      eac_error_code in SEVERE_EPAS_EAC_ERROR_CODES and
      (eac_status == 2 or self._severe_eac_error_frames >= SEVERE_EAC_PERSIST_FRAMES)
    )
    ret.steerFaultPermanent = bool(
      eac_status == 4 or severe_eac_error or epas_steering_fault or epas_steering_reduced or
      epas_toi_fault or epas_stc_fault or epas_ecu1_fault or epas_ecu2_fault or rcm_crush
    )
    ret.vehicleSensorsInvalid = bool(epas_sas_invalid or sas_invalid)
    # stock ACM shows EAC errors when inactive, only fault when EAC is active;
    # transient 0x110 transport codes (7, 8, 9) stay temporary so ExternalController can fall back to torque
    ret.steerFaultTemporary = bool(eac_status == 2 and eac_error_code != 0 and not ret.steerFaultPermanent)
    # EPAS reports a dedicated error when the driver overrides the angle steering request
    ret.steeringDisengage = bool(eac_status == 2 and eac_error_code == 12)  # EPAS_Hands_On_Detn_Err

    if eac_status == 4:
      self.steering_fault_reason = "EPAS_EacStatus_Fault"
    elif severe_eac_error:
      self.steering_fault_reason = EPAS_EAC_ERROR_NAMES.get(eac_error_code, f"EPAS_EacError_{eac_error_code}")
    elif epas_steering_fault:
      self.steering_fault_reason = "EPAS_SteeringFault"
    elif epas_steering_reduced:
      self.steering_fault_reason = "EPAS_SteeringReduced"
    elif epas_toi_fault:
      self.steering_fault_reason = "H_CAN_EPSS_ToiFlt"
    elif epas_stc_fault:
      self.steering_fault_reason = "EPAS_StcFault"
    elif epas_ecu1_fault or epas_ecu2_fault:
      self.steering_fault_reason = "EPAS_DualEcuFault"
    elif rcm_crush:
      self.steering_fault_reason = "RCM_CollisionDetected"
    elif epas_sas_invalid or sas_invalid:
      self.steering_fault_reason = "SAS_SensorInvalid"
    else:
      self.steering_fault_reason = ""

    # Cruise state
    ret.cruiseState.enabled = cp_cam.vl["ACM_Status"]["ACM_FeatureStatus"] == 1
    # TODO: find cruise set speed on CAN
    ret.cruiseState.speed = self.last_speed * CV.KPH_TO_MS
    if not self.CP.openpilotLongitudinalControl:
      ret.cruiseState.speed = -1
    ret.cruiseState.available = True  # cp.vl["VDM_AdasSts"]["VDM_AdasInterfaceStatus"] == 1
    ret.cruiseState.standstill = cp.vl["VDM_AdasSts"]["VDM_AdasVehicleHoldStatus"] == 1

    # ACM_Status->ACM_FaultSupervisorState normally 1, appears to go to 3 when either:
    # 1. car in park/not in drive (normal)
    # 2. something (message from another ECU) ACM relies on is faulty
    #  * ACM_FaultStatus will stay 0 since ACM itself isn't faulted
    # TODO: ACM_FaultStatus hasn't been seen high yet, but log anyway
    ret.accFaulted = (cp_cam.vl["ACM_Status"]["ACM_FaultStatus"] == 1 or
                      # VDM_AdasFaultStatus=Brk_Intv is the default for some reason
                      # VDM_AdasFaultStatus=Cntr_Fault isn't fully understood, but we've seen it in the wild
                      # VDM_AdasFaultStatus=Imps_Cmd was seen when sending it rapidly changing ACC enable commands, or when ACC command drops out
                      cp.vl["VDM_AdasSts"]["VDM_AdasFaultStatus"] in (2, 3))  # 2=Cntr_Fault, 3=Imps_Cmd

    # Gear
    ret.gearShifter = GEAR_MAP.get(int(cp.vl["VDM_PropStatus"]["VDM_Prndl_Status"]), GearShifter.unknown)

    # Doors and seatbelt
    # GEN2 has no CAN signal for these, but stock ACC already handles disengaging
    # door locks prevent opening while driving
    # on standstill, stock ACC disengages when a door is opened or seatbelt is unbuckled
    if not (self.CP.flags & RivianFlags.GEN2):
      ret.doorOpen = any(cp_adas.vl["IndicatorLights"][door] != 2 for door in ("RearDriverDoor", "FrontPassengerDoor", "DriverDoor", "RearPassengerDoor"))
      ret.seatbeltUnlatched = cp.vl["RCM_Status"]["RCM_Status_IND_WARN_BELT_DRIVER"] != 0

    # Blinkers
    ret.leftBlinker = cp_adas.vl["IndicatorLights"]["TurnLightLeft"] in (1, 2)
    ret.rightBlinker = cp_adas.vl["IndicatorLights"]["TurnLightRight"] in (1, 2)

    # Blindspot
    # ret.leftBlindspot = False
    # ret.rightBlindspot = False

    # AEB & FCW
    ret.stockAeb = cp_cam.vl["ACM_AebRequest"]["ACM_EnableRequest"] != 0
    ret.stockFcw = int(cp_cam.vl["ACM_AebRequest"]["ACM_WarnLevel"]) != 0

    # Chassis stability, ABS, trailer sway, & parking brake
    esp_sts = cp.vl["ESP_Status"]
    esp_fault_lamp = any(esp_sts[s] == 1 for s in ("ESP_FaultLamp_ABS", "ESP_FaultLamp_VDC", "ESP_FaultLamp_EBD"))
    ret.espDisabled = bool(int(esp_sts["ESP_Partial_Mode"]) == 2 or esp_fault_lamp)
    ret.espActive = bool(any(esp_sts[s] == 1 for s in ("ESP_Esp_Active", "ESP_Abs_Active", "ESP_Tsm_Active")))
    ret.carFaultedNonCritical = bool(esp_fault_lamp)
    if self.CP_SP.flags & RivianFlagsSP.HAS_EPB_STATUS:
      epb = cp.vl["ESP_EpbStatus"]
      ret.parkingBrake = bool(int(epb["ESP_EpbStatus"]) in (1, 3) or epb["ESP_EpbServiceMode"] == 1)

    # Regen & brake blending telemetry
    self.esp_dtc_active = esp_sts["ESP_Dtc_Active"] == 1
    self.esp_brake_torque = float(esp_sts["ESP_BrkTrq"])
    self.esp_lfc_active = esp_sts["ESP_Lfc_Active"] == 1

    if self.CP_SP.flags & RivianFlagsSP.HAS_BRAKE_BLENDING:
      esp_ib3 = cp.vl["ESPiB3"]
      self.brake_blending_state = int(esp_ib3["ESPiB3_ForceBlendingActive"])
      self.brake_blending_pressure = float(esp_ib3["ESPiB3_pForceBlendingMC"])
    else:
      self.brake_blending_state = 0
      self.brake_blending_pressure = 0.0

    if self.CP_SP.flags & RivianFlagsSP.HAS_VDM_TORQUE:
      trq_f = cp.vl["VDM_Torque_Front"]
      trq_r = cp.vl["VDM_Torque_Rear"]
      regen_actual = 0.0
      if trq_f["VDM_OutputTorqueFrontQ"] == 1:
        regen_actual += min(0.0, float(trq_f["VDM_OutputTorqueFront"]))
      if trq_r["VDM_OutputTorqueRearQ"] == 1:
        regen_actual += min(0.0, float(trq_r["VDM_OutputTorqueRear"]))
      self.regen_torque_nm = regen_actual

      regen_limit = 0.0
      has_limit = False
      if trq_f["VDM_Torque_Front_MinQ"] == 1:
        regen_limit += min(0.0, float(trq_f["VDM_Torque_Front_Min"]))
        has_limit = True
      if trq_r["VDM_Torque_Rear_MinQ"] == 1:
        regen_limit += min(0.0, float(trq_r["VDM_Torque_Rear_Min"]))
        has_limit = True
      self.regen_torque_limit_nm = regen_limit if has_limit else None
      self.regen_saturated = bool(
        self.regen_torque_limit_nm is not None and
        (self.regen_torque_limit_nm > -150.0 or self.regen_torque_nm <= 0.90 * self.regen_torque_limit_nm)
      )
    else:
      self.regen_torque_nm = 0.0
      self.regen_torque_limit_nm = None
      self.regen_saturated = False

    # Messages needed by carcontroller
    self.acm_lka_hba_cmd = copy.copy(cp_cam.vl["ACM_lkaHbaCmd"])
    if not (self.CP.flags & RivianFlags.GEN2):
      self.sccm_wheel_touch = copy.copy(cp.vl["SCCM_WheelTouch"])
    # This message can lag and send two messages at once, make sure we forward all of them
    adas_status_msgs = cp.vl_all["VDM_AdasSts"]
    self.vdm_adas_status = [dict(zip(adas_status_msgs, vals, strict=True)) for vals in zip(*adas_status_msgs.values(), strict=True)]
    # our own longitudinal frames the panda rejected (bus 192 echo)
    rejected = can_parsers[Bus.loopback].vl_all["ACM_longitudinalRequest"]["ACM_longitudinalRequest_Counter"]
    self.long_cmd_rejected_updated = len(rejected) > 0
    if self.long_cmd_rejected_updated:
      self.long_cmd_rejected_counter = int(rejected[-1])

    self.eac_error_code = eac_error_code
    self.eac_status = eac_status
    self.hands_on_level = int(cp.vl["EPAS_SystemStatus"]["EPAS_HandsOnLevel"])

    CarStateExt.update_ext(self, ret, can_parsers, ret_sp)

    return ret, ret_sp

  @staticmethod
  def get_can_parsers(CP, CP_SP):
    pt_messages = []
    if CP_SP.flags & RivianFlagsSP.HAS_SAS_STATUS:
      pt_messages.append(("SAS_Status", float('nan')))
    if CP_SP.flags & RivianFlagsSP.HAS_EPAS_DUAL_ECU:
      pt_messages.extend([("EPASP_Status", float('nan')), ("EPASS_Status", float('nan'))])
    if CP_SP.flags & RivianFlagsSP.HAS_EPB_STATUS:
      pt_messages.append(("ESP_EpbStatus", float('nan')))
    if CP_SP.flags & RivianFlagsSP.HAS_BRAKE_BLENDING:
      pt_messages.append(("ESPiB3", float('nan')))
    if CP_SP.flags & RivianFlagsSP.HAS_VDM_TORQUE:
      pt_messages.extend([("VDM_Torque_Front", float('nan')), ("VDM_Torque_Rear", float('nan'))])

    adas_messages = []
    if CP_SP.flags & RivianFlagsSP.HAS_TSR:
      adas_messages.append(("ACM_tsrCmd", float('nan')))

    return {
      Bus.pt: CANParser(DBC[CP.carFingerprint][Bus.pt], pt_messages, 0),
      Bus.adas: CANParser(DBC[CP.carFingerprint][Bus.pt], adas_messages, 1),
      Bus.cam: CANParser(DBC[CP.carFingerprint][Bus.pt], [], 2),
      # 192 = safety-rejected TX echo of bus 0
      Bus.loopback: CANParser(DBC[CP.carFingerprint][Bus.pt], [("ACM_longitudinalRequest", float('nan'))], 192),
      **CarStateExt.get_parser(CP, CP_SP),
    }
