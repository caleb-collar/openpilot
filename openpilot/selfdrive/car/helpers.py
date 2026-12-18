import capnp
from typing import Any

from openpilot.cereal import custom
from openpilot.common.swaglog import cloudlog
from opendbc.car import structs

_FIELDS = '__dataclass_fields__'  # copy of dataclasses._FIELDS


def is_dataclass(obj):
  """Similar to dataclasses.is_dataclass without instance type check checking"""
  return hasattr(obj, _FIELDS)


def _asdictref_inner(obj) -> dict[str, Any] | Any:
  if is_dataclass(obj):
    ret = {}
    for field in getattr(obj, _FIELDS):  # similar to dataclasses.fields()
      ret[field] = _asdictref_inner(getattr(obj, field))
    return ret
  elif isinstance(obj, (tuple, list)):
    return type(obj)(_asdictref_inner(v) for v in obj)
  else:
    return obj


def asdictref(obj) -> dict[str, Any]:
  """
  Similar to dataclasses.asdict without recursive type checking and copy.deepcopy
  Note that the resulting dict will contain references to the original struct as a result
  """
  if not is_dataclass(obj):
    raise TypeError("asdictref() should be called on dataclass instances")

  return _asdictref_inner(obj)


def convert_to_capnp(struct: structs.CarParamsSP | structs.CarStateSP) -> capnp.lib.capnp._DynamicStructBuilder:
  struct_dict = asdictref(struct)

  if isinstance(struct, structs.CarParamsSP):
    struct_capnp = custom.CarParamsSP.new_message(**struct_dict)
  elif isinstance(struct, structs.CarStateSP):
    struct_capnp = custom.CarStateSP.new_message(**struct_dict)
  else:
    raise ValueError(f"Unsupported struct type: {type(struct)}")

  return struct_capnp


def enforce_vehicle_safety_gate(CP, CI_CC, openpilot_enabled_toggle: bool) -> bool:
  """GaryPilot safety lockout: strictly enforce Rivian R1 platform.

  Any non-Rivian vehicle is permanently locked into passive dashcam-only mode
  with SafetyModel.noOutput so no CAN actuation packets can ever be sent.
  """
  is_rivian = (CP.brand == "rivian")
  if not is_rivian:
    cloudlog.error(
      f"GaryPilot: Non-Rivian vehicle detected (brand='{CP.brand}', fingerprint='{CP.carFingerprint}'). " +
      "Actuation is strictly disabled."
    )
    CP.dashcamOnly = True

  controller_available = CI_CC is not None and openpilot_enabled_toggle and not CP.dashcamOnly
  CP.passive = not controller_available or CP.dashcamOnly
  if CP.passive:
    safety_config = structs.CarParams.SafetyConfig()
    safety_config.safetyModel = structs.CarParams.SafetyModel.noOutput
    CP.safetyConfigs = [safety_config]

  return controller_available


def update_rivian_harness_status(CP, params, CP_SP=None) -> None:
  """Write Rivian hardware diagnostic summary to Params on startup so Sunnylink
  and headless/Comma 4 (mici) sessions always have up-to-date telemetry even if
  the tici Vehicle Settings panel is never opened.
  """
  if CP.brand != "rivian" or CP.carFingerprint == "MOCK":
    return

  from opendbc.car.rivian.values import ModelLine, R1S_WHEELBASE, RivianFlags
  from opendbc.sunnypilot.car.interfaces import has_bsm
  from opendbc.sunnypilot.car.rivian.values import RivianFlagsSP
  is_gen2 = bool(CP.flags & RivianFlags.GEN2)
  angle_ok = not CP.dashcamOnly
  long_ok = bool(CP.alphaLongitudinalAvailable)
  radar_ok = not CP.radarUnavailable
  bsm_ok = has_bsm(CP, CP_SP)
  tsr_ok = CP_SP is not None and bool(CP_SP.flags & RivianFlagsSP.HAS_TSR)
  gen_str = "Gen 2" if is_gen2 else "Gen 1"
  vin = getattr(CP, "carVin", "") or ""
  is_r1s = (len(vin) >= 4 and vin[3] == ModelLine.R1S.value) or abs(CP.wheelbase - R1S_WHEELBASE) < 0.05
  model_str = f"R1S ({CP.wheelbase:.2f}m)" if is_r1s else f"R1T ({CP.wheelbase:.2f}m)"
  summary = (
    f"{model_str} | {gen_str} | Angle: {'OK' if angle_ok else 'None'} | " +
    f"Long: {'OK' if long_ok else 'None'} | Radar: {'32 Tracks' if radar_ok else 'None'} | " +
    f"BSM: {'OK' if bsm_ok else 'None'} | TSR: {'OK' if tsr_ok else 'None'}"
  )
  params.put("RivianHarnessStatus", summary)
