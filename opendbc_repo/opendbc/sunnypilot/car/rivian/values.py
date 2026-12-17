"""
Copyright (c) 2021-, Haibin Wen, sunnypilot, and a number of other contributors.

This file is part of sunnypilot and is licensed under the MIT License.
See the LICENSE.md file in the root directory for more details.
"""
from enum import IntFlag


class RivianFlagsSP(IntFlag):
  LONGITUDINAL_HARNESS_UPGRADE = 1
  HAS_TSR = 2
  HAS_SAS_STATUS = 4
  HAS_EPAS_DUAL_ECU = 8
  HAS_EPB_STATUS = 16
  HAS_BRAKE_BLENDING = 32
  HAS_VDM_TORQUE = 64
