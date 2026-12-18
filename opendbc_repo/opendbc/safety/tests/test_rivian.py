#!/usr/bin/env python3
import itertools
import unittest
import numpy as np

from opendbc.car.lateral import get_max_angle_delta_vm, get_max_angle_vm
from opendbc.car.rivian.ext_controller import get_safety_CP
from opendbc.car.rivian.values import CarControllerParams, RivianSafetyFlags
from opendbc.car.structs import CarParams
from opendbc.car.vehicle_model import VehicleModel
from opendbc.safety import DLC_TO_LEN
import opendbc.safety.tests.common as common
from opendbc.safety.tests.libsafety import libsafety_py


class TestRivianSafetyBase(common.CarSafetyTest, common.AngleSteeringSafetyTest, common.DriverTorqueSteeringSafetyTest,
                           common.SteerRequestCutSafetyTest, common.LongitudinalAccelSafetyTest):

  DBC = "rivian_primary_actuator"
  SAFETY_MODEL = CarParams.SafetyModel.rivian

  TX_MSGS = [[0x100, 0], [0x110, 0], [0x120, 0], [0x321, 2], [0x162, 2]]
  RELAY_MALFUNCTION_ADDRS = {0: (0x100, 0x110, 0x120), 2: (0x321, 0x162)}
  FWD_BLACKLISTED_ADDRS = {0: [0x321, 0x162], 2: [0x100, 0x110, 0x120]}

  # Torque limits
  MAX_TORQUE_LOOKUP = [9, 17], [350, 250]
  DYNAMIC_MAX_TORQUE = True
  MAX_RATE_UP = 3
  MAX_RATE_DOWN = 5
  MAX_RT_DELTA = 125
  DRIVER_TORQUE_ALLOWANCE = 100
  DRIVER_TORQUE_FACTOR = 2

  MIN_VALID_STEERING_FRAMES = 89
  MAX_INVALID_STEERING_FRAMES = 2

  # Angle limits (VM-based, no simple breakpoint rates)
  STEER_ANGLE_MAX = 500
  DEG_TO_CAN = 10
  ANGLE_RATE_BP = None
  ANGLE_RATE_UP = None
  ANGLE_RATE_DOWN = None
  LATERAL_FREQUENCY = 100

  cnt_speed = 0
  cnt_speed_2 = 0
  cnt_torque = 0
  cnt_brake = 0
  cnt_pcm = 0
  cnt_angle_cmd = 0
  cnt_adas = 0

  RX_QUALITY_FLAGS = {
    "ESP_Status": {"ESP_Vehicle_Speed_Q": (1,)},
    "VDM_PropStatus": {"VDM_VehicleSpeedQ": (1,)},
    "iBESP2": {"iBESP2_BrakePedalApplied_Q": (1,)},
  }

  def setUp(self):
    self.VM = VehicleModel(get_safety_CP())
    super().setUp()

  def _get_steer_cmd_angle_max(self, speed):
    return get_max_angle_vm(max(speed, 1), self.VM, CarControllerParams)

  def _torque_driver_msg(self, torque):
    values = {"EPAS_TorsionBarTorque": torque / 100.0, "EPAS_SystemStatus_Counter": self.cnt_torque % 15}
    self.__class__.cnt_torque += 1
    return self.packer.make_can_msg_safety("EPAS_SystemStatus", 0, values)

  def _torque_cmd_msg(self, torque, steer_req=1):
    values = {"ACM_lkaStrToqReq": torque, "ACM_lkaActToi": steer_req}
    return self.packer.make_can_msg_safety("ACM_lkaHbaCmd", 0, values)

  def _angle_cmd_msg(self, angle: float, enabled: bool, increment_timer: bool = True):
    values = {"ACM_SteeringAngleRequest": angle, "ACM_EacEnabled": enabled}
    if increment_timer:
      self.safety.set_timer(self.cnt_angle_cmd * int(1e6 / self.LATERAL_FREQUENCY))
      self.__class__.cnt_angle_cmd += 1
    return self.packer.make_can_msg_safety("ACM_SteeringControl", 0, values)

  def _angle_meas_msg(self, angle: float):
    values = {"EPAS_InternalSas": angle}
    return self.packer.make_can_msg_safety("EPAS_AdasStatus", 0, values)

  def _speed_msg(self, speed, quality_flag=True):
    values = {"ESP_Vehicle_Speed": speed * 3.6, "ESP_Status_Counter": self.cnt_speed % 15,
              "ESP_Vehicle_Speed_Q": 1 if quality_flag else 0}
    self.__class__.cnt_speed += 1
    return self.packer.make_can_msg_safety("ESP_Status", 0, values)

  def _speed_msg_2(self, speed, quality_flag=True):
    # Rivian has a dynamic max torque limit based on speed, so it checks two sources
    return self._user_gas_msg(0, speed, quality_flag)

  def _user_brake_msg(self, brake, quality_flag=True):
    values = {"iBESP2_BrakePedalApplied": brake, "iBESP2_BrakePedalApplied_Q": 1 if quality_flag else 2,
              "iBESP2_AliveCounter": self.cnt_brake % 15}
    self.__class__.cnt_brake += 1
    return self.packer.make_can_msg_safety("iBESP2", 0, values)

  def _user_gas_msg(self, gas, speed=0, quality_flag=True, prndl=4, prndl_req=0):
    values = {"VDM_AcceleratorPedalPosition": gas, "VDM_VehicleSpeed": speed * 3.6,
              "VDM_PropStatus_Counter": self.cnt_speed_2 % 15, "VDM_VehicleSpeedQ": 1 if quality_flag else 0,
              "VDM_Prndl_Status": prndl, "VDM_Prndl_Request": prndl_req}
    self.__class__.cnt_speed_2 += 1
    return self.packer.make_can_msg_safety("VDM_PropStatus", 0, values)

  def _lkas_button_msg(self, req, extra_upper_bits=False):
    values = {"VDM_UserAdasRequest": req, "VDM_AdasStatus_Counter": self.cnt_adas % 15}
    if extra_upper_bits:
      values["VDM_AdasVehicleHoldStatus"] = 5
    self.__class__.cnt_adas += 1
    return self.packer.make_can_msg_safety("VDM_AdasSts", 0, values)

  def _pcm_status_msg(self, enable):
    values = {"ACM_FeatureStatus": enable, "ACM_Unkown1": 1, "ACM_Status_Counter": self.cnt_pcm % 15}
    self.__class__.cnt_pcm += 1
    return self.packer.make_can_msg_safety("ACM_Status", 2, values)

  def _accel_msg(self, accel: float):
    values = {"ACM_AccelerationRequest": accel}
    return self.packer.make_can_msg_safety("ACM_longitudinalRequest", 0, values)

  def test_angle_cmd_when_enabled(self):
    # VM-based limits tested in test_lateral_accel_limit and test_lateral_jerk_limit
    pass

  def _can_to_deg(self, can_val):
    return can_val / self.DEG_TO_CAN

  @staticmethod
  def _round_speed(speed):
    """Round speed through CAN encoding to match what safety computes after fudge"""
    speed_kph_can = round((speed + 1) * 3.6 / 0.01) * 0.01
    stored = round(speed_kph_can / 3.6 * 1000)
    return max(stored / 1000.0 - 1.0, 1.0)

  def test_lateral_accel_limit(self):
    for speed in np.linspace(0, 40, 100):
      speed = max(self._round_speed(speed), 1)
      for sign in (-1, 1):
        self.safety.set_controls_allowed(True)
        self._reset_speed_measurement(speed + 1)

        # safety: max_angle_can = (max_angle_deg * DEG_TO_CAN) + 1
        max_angle_can = int(get_max_angle_vm(speed, self.VM, CarControllerParams) * self.DEG_TO_CAN) + 1
        max_angle_can = min(max_angle_can, self.STEER_ANGLE_MAX * self.DEG_TO_CAN)

        # at limit
        self.safety.set_desired_angle_last(max_angle_can * sign)
        self.assertTrue(self._tx(self._angle_cmd_msg(self._can_to_deg(max_angle_can) * sign, True)))

        # 1 unit above limit
        above_can = max_angle_can + 1
        above_deg = self._can_to_deg(above_can) * sign
        self._tx(self._angle_cmd_msg(above_deg, True))
        should_tx = above_can > self.STEER_ANGLE_MAX * self.DEG_TO_CAN
        self.assertEqual(should_tx, self._tx(self._angle_cmd_msg(above_deg, True)))

  def test_max_angle_clamp_when_inactive(self):
    # Inactive angle commands clamp angle_meas to [-STEER_ANGLE_MAX, +STEER_ANGLE_MAX] +/- 1 unit
    self.safety.set_controls_allowed(False)
    for sign in (-1, 1):
      self._reset_angle_measurement((self.STEER_ANGLE_MAX + 50) * sign)
      at_clamp = (self.STEER_ANGLE_MAX + 1 / self.DEG_TO_CAN) * sign
      past_clamp = (self.STEER_ANGLE_MAX + 2 / self.DEG_TO_CAN) * sign
      self.assertTrue(self._tx(self._angle_cmd_msg(at_clamp, False)))
      self.assertFalse(self._tx(self._angle_cmd_msg(past_clamp, False)))

  def test_lateral_jerk_limit(self):
    for speed in np.linspace(0, 40, 100):
      speed = max(self._round_speed(speed), 1)
      for sign in (-1, 1):
        self.safety.set_controls_allowed(True)
        self._reset_speed_measurement(speed + 1)
        self._tx(self._angle_cmd_msg(0, True))

        # safety: max_delta_can = (max_delta_deg * DEG_TO_CAN) + 1
        max_delta_can = int(get_max_angle_delta_vm(speed, self.VM, CarControllerParams) * self.DEG_TO_CAN) + 1

        # within limits
        self.assertTrue(self._tx(self._angle_cmd_msg(self._can_to_deg(max_delta_can) * sign, True)))
        self.assertTrue(self._tx(self._angle_cmd_msg(self._can_to_deg(max_delta_can) * sign, True)))
        self.assertTrue(self._tx(self._angle_cmd_msg(0, True)))

        # too high rate
        above_can = max_delta_can + 1
        self.assertFalse(self._tx(self._angle_cmd_msg(self._can_to_deg(above_can) * sign, True)))

        # recover
        self.safety.set_desired_angle_last(round(self._can_to_deg(above_can) * sign * self.DEG_TO_CAN))
        self.assertTrue(self._tx(self._angle_cmd_msg(self._can_to_deg(above_can) * sign, True)))
        self.assertFalse(self._tx(self._angle_cmd_msg(0, True)))
        self.assertTrue(self._tx(self._angle_cmd_msg(0, True)))

  def test_wheel_touch(self):
    # For hiding hold wheel alert on engage
    for controls_allowed in (True, False):
      self.safety.set_controls_allowed(controls_allowed)
      values = {
        "SCCM_WheelTouch_HandsOn": 1 if controls_allowed else 0,
        "SCCM_WheelTouch_CapacitiveValue": 100 if controls_allowed else 0,
        "SCCM_WheelTouch_Calibration": 100,
      }
      self.assertTrue(self._tx(self.packer.make_can_msg_safety("SCCM_WheelTouch", 2, values)))

  def test_enable_control_allowed_with_mads_button(self):
    self._rx(self._user_gas_msg(0))
    super().test_enable_control_allowed_with_mads_button()

  def test_alt_exp_before_safety_mode_keeps_mads(self):
    self.safety.set_mads_params(True, False, False)
    self._reset_safety_hooks()
    self.assertTrue(self.safety.get_enable_mads())
    self._rx(self._user_gas_msg(0))
    self._rx(self._lkas_button_msg(True))
    self._rx(self._lkas_button_msg(False))
    self.assertTrue(self.safety.get_controls_allowed_lateral())

  def test_engage_with_brake_pressed(self):
    for enable_mads in (True, False):
      with self.subTest("enable_mads", mads_enabled=enable_mads):
        for pause_lateral_on_brake in (True, False):
          with self.subTest("pause_lateral_on_brake", pause_lateral_on_brake=pause_lateral_on_brake):
            self.safety.init_tests()
            self.safety.set_mads_params(enable_mads, False, pause_lateral_on_brake)
            self._rx(self._user_gas_msg(0))
            self._rx(self._user_brake_msg(True))
            self._rx(self._lkas_button_msg(True))
            self.assertFalse(self.safety.get_controls_allowed_lateral())
            self._rx(self._lkas_button_msg(False))
            self._rx(self._speed_msg(0))
            self.assertEqual(enable_mads and not pause_lateral_on_brake, self.safety.get_controls_allowed_lateral())

  def test_mads_button_gated_on_cruise(self):
    self._rx(self._user_gas_msg(0))
    for cruise in (False, True):
      self._rx(self._pcm_status_msg(1 if cruise else 0))
      for extra_bits in (False, True):
        self._rx(self._lkas_button_msg(0, extra_upper_bits=extra_bits))
        self._rx(self._lkas_button_msg(1, extra_upper_bits=extra_bits))
        # Must NOT fire while UP_1 is still held
        self.assertEqual(self.safety.get_mads_button_press(), 0, f"hold cruise={cruise}, extra_bits={extra_bits}")
        # Clean release (1 -> 0) pulses MADS button only when ACC is off
        self._rx(self._lkas_button_msg(0, extra_upper_bits=extra_bits))
        expected = 0 if cruise else 1
        self.assertEqual(self.safety.get_mads_button_press(), expected, f"release cruise={cruise}, extra_bits={extra_bits}")
        # Subsequent IDLE frame clears pulse back to 0
        self._rx(self._lkas_button_msg(0, extra_upper_bits=extra_bits))
        self.assertEqual(self.safety.get_mads_button_press(), 0)
    # Value 5 (0b101) shares low 2 bits with UP_1 (1) and must not trigger MADS
    self._rx(self._pcm_status_msg(0))
    self._rx(self._lkas_button_msg(5))
    self._rx(self._lkas_button_msg(0))
    self.assertEqual(self.safety.get_mads_button_press(), 0)

  def test_mads_button_up_2_suppression(self):
    self._rx(self._user_gas_msg(0))
    self._rx(self._lkas_button_msg(2))
    self.assertEqual(self.safety.get_mads_button_press(), 0)
    # sending UP_1 immediately after UP_2 (spring-back) must be suppressed even on release
    self._rx(self._lkas_button_msg(1))
    self.assertEqual(self.safety.get_mads_button_press(), 0)
    self._rx(self._lkas_button_msg(0))
    self.assertEqual(self.safety.get_mads_button_press(), 0)
    # sending UP_1 immediately after DOWN_1 (3) must be allowed on clean release
    self._rx(self._lkas_button_msg(3))
    self.assertEqual(self.safety.get_mads_button_press(), 0)
    self._rx(self._lkas_button_msg(1))
    self.assertEqual(self.safety.get_mads_button_press(), 0)
    self._rx(self._lkas_button_msg(0))
    self.assertEqual(self.safety.get_mads_button_press(), 1)
    self._rx(self._lkas_button_msg(0))
    self.assertEqual(self.safety.get_mads_button_press(), 0)

  def test_mads_button_multi_frame_sweep_to_up_2(self):
    for hold_frames in (1, 2, 5, 19, 20):
      with self.subTest(hold_frames=hold_frames):
        self.safety.init_tests()
        self._rx(self._user_gas_msg(0))
        self._rx(self._lkas_button_msg(0))
        for _ in range(hold_frames):
          self._rx(self._lkas_button_msg(1))
          self.assertEqual(self.safety.get_mads_button_press(), 0)
        # Sweep hits UP_2, springs back through UP_1 to IDLE: never pulses MADS
        for req in (2, 2, 1, 0, 0):
          self._rx(self._lkas_button_msg(req))
          self.assertEqual(self.safety.get_mads_button_press(), 0)

  def test_mads_button_hold_duration_boundary(self):
    # 20 frames (400 ms at 50 Hz) is the maximum valid tap; 21+ frames aborts (Neutral shift hold)
    for hold_frames, expected in ((1, 1), (5, 1), (20, 1), (21, 0), (22, 0)):
      with self.subTest(hold_frames=hold_frames):
        self.safety.init_tests()
        self._rx(self._user_gas_msg(0))
        self._rx(self._lkas_button_msg(0))
        for _ in range(hold_frames):
          self._rx(self._lkas_button_msg(1))
          self.assertEqual(self.safety.get_mads_button_press(), 0)
        self._rx(self._lkas_button_msg(0))
        self.assertEqual(self.safety.get_mads_button_press(), expected)
        self._rx(self._lkas_button_msg(0))
        self.assertEqual(self.safety.get_mads_button_press(), 0)

  def test_mads_button_prndl_drive_and_request_gate(self):
    for prndl in range(6):
      for prndl_req in range(6):
        with self.subTest(prndl=prndl, prndl_req=prndl_req):
          self.safety.init_tests()
          self._rx(self._user_gas_msg(0, prndl=prndl, prndl_req=prndl_req))
          self._rx(self._lkas_button_msg(0))
          self._rx(self._lkas_button_msg(1))
          self._rx(self._lkas_button_msg(0))
          expected = 1 if (prndl == 4 and prndl_req in (0, 4)) else 0
          self.assertEqual(self.safety.get_mads_button_press(), expected)

    # 0x150 arriving in Drive mid-hold must preserve the valid UP_1 gesture
    self.safety.init_tests()
    self._rx(self._user_gas_msg(0, prndl=4, prndl_req=0))
    self._rx(self._lkas_button_msg(0))
    self._rx(self._lkas_button_msg(1))
    self._rx(self._user_gas_msg(0, prndl=4, prndl_req=0))
    self._rx(self._lkas_button_msg(0))
    self.assertEqual(self.safety.get_mads_button_press(), 1)

    # Leaving Drive (status or request) mid-hold aborts the gesture even if Drive returns before release
    for bad_prndl, bad_req in ((2, 0), (3, 0), (4, 2), (4, 3)):
      with self.subTest(mid_hold_prndl=bad_prndl, mid_hold_req=bad_req):
        self.safety.init_tests()
        self._rx(self._user_gas_msg(0, prndl=4, prndl_req=0))
        self._rx(self._lkas_button_msg(0))
        self._rx(self._lkas_button_msg(1))
        self._rx(self._user_gas_msg(0, prndl=bad_prndl, prndl_req=bad_req))
        self._rx(self._user_gas_msg(0, prndl=4, prndl_req=0))
        self._rx(self._lkas_button_msg(0))
        self.assertEqual(self.safety.get_mads_button_press(), 0)

  def test_mads_button_cruise_engages_mid_hold(self):
    self.safety.init_tests()
    self._rx(self._user_gas_msg(0))
    self._rx(self._pcm_status_msg(0))
    self._rx(self._lkas_button_msg(0))
    self._rx(self._lkas_button_msg(1))
    self._rx(self._pcm_status_msg(1))
    self._rx(self._lkas_button_msg(0))
    self.assertEqual(self.safety.get_mads_button_press(), 0)

  def test_b5b_up_1_with_acc_on_remain_active_or_pause(self):
    """INTEGRATION_PLAN B5b, panda side. ACC on, steering mode REMAIN_ACTIVE or PAUSE, driver taps UP_1."""
    for disengage_on_brake, pause_on_brake in ((False, False), (False, True)):  # REMAIN_ACTIVE, PAUSE
      with self.subTest(pause_on_brake=pause_on_brake):
        self.safety.init_tests()
        self.safety.set_mads_params(True, disengage_on_brake, pause_on_brake)
        self._rx(self._speed_msg(10))
        self._rx(self._speed_msg_2(10))
        self._rx(self._lkas_button_msg(0))

        # engaged with stock ACC: the panda grants longitudinal and MADS lateral, Python reports MADS engaged
        self.safety.set_heartbeat_engaged_mads(True)
        self._rx(self._pcm_status_msg(0))
        self._rx(self._pcm_status_msg(1))
        self.assertTrue(self.safety.get_controls_allowed())
        self.assertTrue(self.safety.get_controls_allowed_lateral())

        # UP_1 while ACC is engaged: no MADS press on the panda side, lateral unchanged
        self._rx(self._lkas_button_msg(1))
        self.assertEqual(self.safety.get_mads_button_press(), 0)
        self.assertTrue(self.safety.get_controls_allowed_lateral())

        # the car cancels ACC natively; Python has dropped lateral and only sends EacEnabled=0 from
        # this point on. Every EacEnabled=0 frame must be accepted even while controls_allowed_lateral is still True.
        self._rx(self._pcm_status_msg(0))
        self.assertFalse(self.safety.get_controls_allowed())
        self.assertTrue(self._tx(self._angle_cmd_msg(0, False)))

        # Python heartbeat now reports MADS disengaged; panda revokes lateral within 3 heartbeats
        self.safety.set_heartbeat_engaged_mads(False)
        for _ in range(4):
          self.safety.safety_tick()
          self.assertTrue(self._tx(self._angle_cmd_msg(0, False)))
        self.assertFalse(self.safety.get_controls_allowed_lateral())

        # consistent end state: not-steering frames still accepted, steering frames now refused
        self.assertTrue(self._tx(self._angle_cmd_msg(0, False)))
        self.assertFalse(self._tx(self._angle_cmd_msg(0, True)))

        # and the release of UP_1 must not re-engage anything
        self._rx(self._lkas_button_msg(0))
        self.assertEqual(self.safety.get_mads_button_press(), 0)
        self.assertFalse(self.safety.get_controls_allowed_lateral())


class TestRivianStockSafety(TestRivianSafetyBase):

  LONGITUDINAL = False

  def test_adas_status(self):
    # For canceling stock ACC
    for controls_allowed in (True, False):
      self.safety.set_controls_allowed(controls_allowed)
      for interface_status in range(4):
        values = {"VDM_AdasInterfaceStatus": interface_status}
        self.assertTrue(self._tx(self.packer.make_can_msg_safety("VDM_AdasSts", 2, values)))


class TestRivianLongitudinalSafety(TestRivianSafetyBase):

  SAFETY_PARAM = RivianSafetyFlags.LONG_CONTROL

  TX_MSGS = [[0x100, 0], [0x110, 0], [0x120, 0], [0x321, 2], [0x160, 0], [0x162, 2]]
  RELAY_MALFUNCTION_ADDRS = {0: (0x100, 0x110, 0x120, 0x160), 2: (0x321, 0x162)}
  FWD_BLACKLISTED_ADDRS = {0: [0x321, 0x162], 2: [0x100, 0x110, 0x120, 0x160]}


class TestRivianIgnition(common.SafetyTestBase):
  DBC = "rivian_primary_actuator"
  SAFETY_MODEL = None

  def _msg_epas(self, counter, mode, bus=0, length_delta=0, noise=False):
    msg = self.packer.make_can_msg_safety("VDM_OutputSignals", bus,
                                          {"VDM_OutputSigs_Counter": counter % 15,
                                           "VDM_EpasPowerMode": mode})
    if noise:
      data = bytearray(msg[0].data[0:8])
      data[1] |= 0xF0
      data[7] |= 0xCF
      msg = libsafety_py.make_CANPacket(msg[0].addr, bus, bytes(data))
    if length_delta:
      length = DLC_TO_LEN[msg[0].data_len_code] + length_delta
      msg = libsafety_py.make_CANPacket(msg[0].addr, bus, bytes(msg[0].data[0:length]))
    return msg

  def _msg_prop(self, counter, prndl, bus=0, length_delta=0, noise=False):
    msg = self.packer.make_can_msg_safety("VDM_PropStatus", bus,
                                          {"VDM_PropStatus_Counter": counter % 15,
                                           "VDM_Prndl_Status": prndl})
    if noise:
      data = bytearray(msg[0].data[0:7])
      data[1] |= 0xF0
      data[2] |= 0xF0
      msg = libsafety_py.make_CANPacket(msg[0].addr, bus, bytes(data))
    if length_delta:
      length = DLC_TO_LEN[msg[0].data_len_code] + length_delta
      msg = libsafety_py.make_CANPacket(msg[0].addr, bus, bytes(msg[0].data[0:length]))
    return msg

  def _ignition(self, msg, read: bool) -> bool:
    self.safety.ignition_can_cnt = 1234
    self.safety.ignition_can_hook(msg)
    self.assertEqual(read, self.safety.ignition_can_cnt == 0, "msg read" if read else "msg ignored")
    return self.safety.get_ignition_can()

  def test_epas_and_prndl_matrix(self):
    # Full matrix of EPAS power mode (0..3) x PRNDL (0..15) with and without noise bits
    for noise in (False, True):
      for epas_mode, prndl in itertools.product(range(4), range(16)):
        expected = (epas_mode == 1) and (2 <= prndl <= 4)
        # Order A: EPAS first, then PRNDL
        self.safety.init_tests()
        self.assertFalse(self._ignition(self._msg_epas(0, epas_mode, noise=noise), read=False))
        self.assertFalse(self._ignition(self._msg_epas(1, epas_mode, noise=noise), read=True))
        self.assertFalse(self._ignition(self._msg_prop(0, prndl, noise=noise), read=False))
        self.assertEqual(expected, self._ignition(self._msg_prop(1, prndl, noise=noise), read=True))

        # Order B: PRNDL first, then EPAS
        self.safety.init_tests()
        self.assertFalse(self._ignition(self._msg_prop(0, prndl, noise=noise), read=False))
        self.assertFalse(self._ignition(self._msg_prop(1, prndl, noise=noise), read=True))
        self.assertFalse(self._ignition(self._msg_epas(0, epas_mode, noise=noise), read=False))
        self.assertEqual(expected, self._ignition(self._msg_epas(1, epas_mode, noise=noise), read=True))

  def test_counter_wrap_and_skip_epas(self):
    for counter in range(15):
      self.safety.init_tests()
      self._ignition(self._msg_prop(0, 4), read=False)
      self._ignition(self._msg_prop(1, 4), read=True)
      self.assertFalse(self._ignition(self._msg_epas(counter, 1), read=False))
      self.assertTrue(self._ignition(self._msg_epas(counter + 1, 1), read=True))
      # Skipped and repeated counters are ignored
      self.assertTrue(self._ignition(self._msg_epas(counter + 3, 0), read=False))
      self.assertTrue(self._ignition(self._msg_epas(counter + 3, 0), read=False))
      # Next consecutive counter turns ignition off
      self.assertFalse(self._ignition(self._msg_epas(counter + 4, 0), read=True))

  def test_counter_wrap_and_skip_prop(self):
    for counter in range(15):
      self.safety.init_tests()
      self._ignition(self._msg_epas(0, 1), read=False)
      self._ignition(self._msg_epas(1, 1), read=True)
      self.assertFalse(self._ignition(self._msg_prop(counter, 4), read=False))
      self.assertTrue(self._ignition(self._msg_prop(counter + 1, 4), read=True))
      # Skipped and repeated counters are ignored
      self.assertTrue(self._ignition(self._msg_prop(counter + 3, 1), read=False))
      self.assertTrue(self._ignition(self._msg_prop(counter + 3, 1), read=False))
      # Next consecutive counter shifts to Park -> ignition off
      self.assertFalse(self._ignition(self._msg_prop(counter + 4, 1), read=True))

  def test_init_resets_state_and_counters(self):
    # Latch on, then reset: both counters and latched epas/prndl state must clear
    self.safety.init_tests()
    self._ignition(self._msg_epas(0, 1), read=False)
    self._ignition(self._msg_prop(0, 4), read=False)
    self.safety.init_tests()
    # Counter 1 alone must be ignored after reset
    self.assertFalse(self._ignition(self._msg_epas(1, 1), read=False))
    self.assertFalse(self._ignition(self._msg_prop(1, 4), read=False))

    # Latch ON, then init_tests(): sending only PRNDL Drive must stay False (rivian_epas_on reset)
    self._ignition(self._msg_epas(2, 1), read=True)
    self._ignition(self._msg_prop(2, 4), read=True)
    self.assertTrue(self.safety.get_ignition_can())
    self.safety.init_tests()
    self._ignition(self._msg_prop(0, 4), read=False)
    self.assertFalse(self._ignition(self._msg_prop(1, 4), read=True))
    # Sending only EPAS ON must stay False (rivian_prndl reset to Park=1)
    self.safety.init_tests()
    self._ignition(self._msg_epas(0, 1), read=False)
    self.assertFalse(self._ignition(self._msg_epas(1, 1), read=True))

  def test_wrong_bus_and_length(self):
    for bus in (1, 2, 3):
      self.safety.init_tests()
      self._ignition(self._msg_epas(0, 1), read=False)
      self._ignition(self._msg_epas(1, 1), read=True)
      self._ignition(self._msg_prop(0, 4), read=False)
      self.assertTrue(self._ignition(self._msg_prop(1, 4), read=True))
      # Wrong bus ignored and does not advance counter
      self.assertTrue(self._ignition(self._msg_epas(2, 0, bus=bus), read=False))
      self.assertTrue(self._ignition(self._msg_prop(2, 1, bus=bus), read=False))
      # Good counter 2 still follows counter 1
      self.assertFalse(self._ignition(self._msg_prop(2, 1, bus=0), read=True))

    for epas_delta, prop_delta in ((-1, -1), (4, 1)):
      self.safety.init_tests()
      self._ignition(self._msg_epas(0, 1), read=False)
      self._ignition(self._msg_epas(1, 1), read=True)
      self._ignition(self._msg_prop(0, 4), read=False)
      self.assertTrue(self._ignition(self._msg_prop(1, 4), read=True))
      self.assertTrue(self._ignition(self._msg_epas(2, 0, length_delta=epas_delta), read=False))
      self.assertTrue(self._ignition(self._msg_prop(2, 1, length_delta=prop_delta), read=False))
      self.assertFalse(self._ignition(self._msg_epas(2, 0), read=True))


if __name__ == "__main__":
  unittest.main()
