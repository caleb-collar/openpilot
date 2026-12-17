from opendbc.car import get_safety_config, structs
from opendbc.car.interfaces import CarInterfaceBase
from opendbc.car.rivian.carcontroller import CarController
from opendbc.car.rivian.carstate import CarState
from opendbc.car.rivian.radar_interface import RadarInterface
from opendbc.car.rivian.values import RivianFlags, RivianSafetyFlags, set_model_line_specs
from opendbc.sunnypilot.car.rivian.values import RivianFlagsSP


class CarInterface(CarInterfaceBase):
  CarState = CarState
  CarController = CarController
  RadarInterface = RadarInterface

  @staticmethod
  def _get_params(ret: structs.CarParams, candidate, fingerprint, car_fw, alpha_long, is_release, docs) -> structs.CarParams:
    ret.brand = "rivian"

    ret.safetyConfigs = [get_safety_config(structs.CarParams.SafetyModel.rivian)]

    # GEN2 (2025+) doesn't have SCCM_WheelTouch on the bus
    if 0x321 not in fingerprint.get(0, {}):
      ret.flags |= RivianFlags.GEN2.value

    # no angle upgrade installed
    if 0x1310 not in fingerprint.get(1, {}):
      ret.dashcamOnly = True

    ret.steerActuatorDelay = 0.1
    ret.steerAtStandstill = True
    ret.steerLimitTimer = 0.4
    CarInterfaceBase.configure_torque_tune(candidate, ret.lateralTuning)

    # torque is the primary channel, the angle command comes in via actuators.steeringAngleDeg
    ret.steerControlType = structs.CarParams.SteerControlType.torque
    ret.radarUnavailable = True

    # Longitudinal control requires longitudinal harness upgrade / XNOR XTREME hardware check (0x131a on bus 1)
    ret.alphaLongitudinalAvailable = 0x131a in fingerprint.get(1, {})
    if alpha_long and ret.alphaLongitudinalAvailable:
      ret.openpilotLongitudinalControl = True
      ret.safetyConfigs[0].safetyParam |= RivianSafetyFlags.LONG_CONTROL.value

    ret.longitudinalActuatorDelay = 0.25
    ret.stopAccel = -0.2
    ret.longitudinalTuning.kiBP = [0.]
    ret.longitudinalTuning.kiV = [0.2]

    return ret

  @staticmethod
  def _get_params_sp(stock_cp: structs.CarParams, ret: structs.CarParamsSP, candidate, fingerprint: dict[int, dict[int, int]],
                     car_fw: list[structs.CarParams.CarFw], alpha_long: bool, is_release_sp: bool, docs: bool) -> structs.CarParamsSP:
    # get_car assigns the VIN before this stage, and constructs the controller afterwards.
    set_model_line_specs(stock_cp)

    if 0x131a in fingerprint.get(1, {}):
      ret.flags |= RivianFlagsSP.LONGITUDINAL_HARNESS_UPGRADE.value
      stock_cp.radarUnavailable = False
      stock_cp.alphaLongitudinalAvailable = True

    fp_pt = fingerprint.get(0, {})
    fp_cam = fingerprint.get(2, {})
    if 0x370 in fp_cam:
      ret.flags |= RivianFlagsSP.HAS_TSR.value
    if 0x040 in fp_pt:
      ret.flags |= RivianFlagsSP.HAS_SAS_STATUS.value
    if 0x350 in fp_pt and 0x360 in fp_pt:
      ret.flags |= RivianFlagsSP.HAS_EPAS_DUAL_ECU.value
    if 0x32B in fp_pt:
      ret.flags |= RivianFlagsSP.HAS_EPB_STATUS.value
    if 0x38D in fp_pt:
      ret.flags |= RivianFlagsSP.HAS_BRAKE_BLENDING.value
    if 0x211 in fp_pt and 0x212 in fp_pt:
      ret.flags |= RivianFlagsSP.HAS_VDM_TORQUE.value

    if alpha_long and stock_cp.alphaLongitudinalAvailable:
      stock_cp.openpilotLongitudinalControl = True
      stock_cp.safetyConfigs[0].safetyParam |= RivianSafetyFlags.LONG_CONTROL.value

    return ret
