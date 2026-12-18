"""Rivian-specific regen and hydraulic brake-blending longitudinal shaping.

Shapes comfort-band deceleration commands (above URGENT_DECEL_THRESHOLD) across
Bosch iBooster force-blending transitions (ESPiB3_ForceBlendingActive / ESP_BrkTrq),
cold/high-SoC regen saturation (VDM_Torque_Front/Rear Min limits), and Drag Torque
Control regen slip (ESP_Dtc_Active), while strictly passing urgent/emergency braking,
standstill hold/launch, and direct release out of urgent braking through without
attenuation or delay.
"""
from __future__ import annotations

import numpy as np

from opendbc.car.rivian.values import CarControllerParams

DT = 0.01  # 100 Hz carcontroller tick
URGENT_DECEL_THRESHOLD = -1.5        # m/s^2: hard/emergency braking bypasses comfort shaping
DTC_URGENT_THRESHOLD = -1.2          # m/s^2: urgent braking during DTC still passes through
DTC_SOFT_DECEL_CAP = -0.4            # m/s^2: cushion mild regen while ESP_Dtc_Active is fighting slip
HYDRAULIC_BRAKE_TORQUE_THRESHOLD = -50.0  # Nm: ESP_BrkTrq indicating active friction brake blending
MAX_DECEL_JERK_BLEND = 1.8           # m/s^3 downward across regen <-> hydraulic blend handoff
MAX_RELEASE_JERK_BLEND = 2.5         # m/s^3 upward release from hydraulic blend


class RivianLongitudinalBlender:
  def __init__(self) -> None:
    self.accel_last: float = 0.0

  def reset(self, accel: float = 0.0) -> None:
    self.accel_last = float(np.clip(accel, CarControllerParams.ACCEL_MIN, CarControllerParams.ACCEL_MAX))

  def update(
    self,
    accel_cmd: float,
    long_enabled: bool,
    blending_state: int,
    esp_brake_torque: float,
    dtc_active: bool,
    regen_saturated: bool,
    enabled: bool = True,
    standstill: bool = False,
  ) -> float:
    accel_cmd = float(np.clip(accel_cmd, CarControllerParams.ACCEL_MIN, CarControllerParams.ACCEL_MAX))

    if not long_enabled or not enabled or standstill:
      self.accel_last = accel_cmd
      return accel_cmd

    # Ironclad safety invariant: never attenuate or delay urgent/emergency braking
    if accel_cmd <= URGENT_DECEL_THRESHOLD:
      self.accel_last = accel_cmd
      return accel_cmd

    # Never trap brake release when transitioning directly from urgent braking to release/accel
    if accel_cmd >= 0.0 and self.accel_last <= URGENT_DECEL_THRESHOLD:
      self.accel_last = accel_cmd
      return accel_cmd

    target = accel_cmd
    # Cushion mild regen decel when Bosch ESP Drag Torque Control is actively mitigating tire slip
    if dtc_active and DTC_URGENT_THRESHOLD < accel_cmd < DTC_SOFT_DECEL_CAP:
      target = DTC_SOFT_DECEL_CAP

    blending_active = (blending_state in (1, 2)) or (esp_brake_torque < HYDRAULIC_BRAKE_TORQUE_THRESHOLD)
    if blending_active or (regen_saturated and target < 0.0) or dtc_active:
      max_down = MAX_DECEL_JERK_BLEND * DT
      max_up = MAX_RELEASE_JERK_BLEND * DT
      up_base = max(self.accel_last, URGENT_DECEL_THRESHOLD)
      target = float(np.clip(target, self.accel_last - max_down, up_base + max_up))

    target = float(np.clip(target, CarControllerParams.ACCEL_MIN, CarControllerParams.ACCEL_MAX))
    self.accel_last = target
    return target
