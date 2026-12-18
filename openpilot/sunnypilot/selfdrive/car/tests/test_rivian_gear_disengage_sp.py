#!/usr/bin/env python3
"""Rivian reverse-gear entry must disengage MADS, not leave it paused.

mads.update_events() rewrites reverseGear into silentReverseGear + silentLkasDisable
(ET.USER_DISABLE), and the MADS state machine's USER_DISABLE branch routes that to
State.paused. paused auto-resumes to Mode B the instant Drive is re-selected, so lateral
silently re-arms mid parking shuffle.

CarSpecificEventsSP works around it by emitting lkasDisable on two consecutive frames:
frame N loses the race against silentLkasDisable, frame N+1 wins because
transition_paused_state() is already a no-op. These tests pin that two-frame shape, since
it is timing-sensitive and easy to break without noticing.
"""
from openpilot.cereal import custom, log
from opendbc.car import structs
from openpilot.selfdrive.selfdrived.events import Events
from openpilot.sunnypilot.selfdrive.car.car_specific import CarSpecificEventsSP

EventName = log.OnroadEvent.EventName
EventNameSP = custom.OnroadEventSP.EventName
GearShifter = structs.CarState.GearShifter

DRIVE = GearShifter.drive
REVERSE = GearShifter.reverse
PARK = GearShifter.park
NEUTRAL = GearShifter.neutral


def _disables(gears):
  """Feed a gear sequence through one CarSpecificEventsSP, one update() per gear.

  Returns whether lkasDisable was emitted on each frame.
  """
  CP = structs.CarParams.new_message()
  CP.brand = 'rivian'
  ev = CarSpecificEventsSP(CP, structs.CarParamsSP())

  out = []
  for gear in gears:
    CS = structs.CarState.new_message()
    CS.gearShifter = gear
    out.append(ev.update(CS, Events()).has(EventNameSP.lkasDisable))
  return out


class TestRivianGearDisengage:
  def test_reverse_entry_fires_exactly_two_frames(self):
    # frame N loses to silentLkasDisable -> paused, frame N+1 lands State.disabled
    assert _disables([DRIVE, DRIVE, REVERSE, REVERSE, REVERSE, REVERSE]) == [False, False, True, True, False, False]

  def test_back_to_drive_does_not_refire(self):
    assert _disables([REVERSE, REVERSE, DRIVE, DRIVE]) == [True, True, False, False]

  def test_each_reverse_entry_disengages_again(self):
    # a parking shuffle: every shift into reverse must disengage on its own
    assert _disables([DRIVE, REVERSE, REVERSE, DRIVE, REVERSE, REVERSE]) == [False, True, True, False, True, True]

  def test_single_frame_reverse_blip(self):
    # the pair never completes, but the first lkasDisable is still emitted
    assert _disables([DRIVE, REVERSE, DRIVE]) == [False, True, False]

  def test_drive_never_disengages(self):
    assert _disables([DRIVE] * 6) == [False] * 6

  def test_park_entry_still_fires_two_frames(self):
    # guards the pre-existing park path against interference from the reverse block
    assert _disables([DRIVE, PARK, PARK, PARK]) == [False, True, True, False]

  def test_neutral_entry_fires_exactly_two_frames(self):
    # shifting to neutral must also emit two consecutive lkasDisable frames so MADS never traps in paused
    assert _disables([DRIVE, DRIVE, NEUTRAL, NEUTRAL, NEUTRAL, DRIVE]) == [False, False, True, True, False, False]

  def test_pcm_enable_suppressed_in_park_reverse_and_neutral(self):
    CP = structs.CarParams.new_message()
    CP.brand = 'rivian'
    ev = CarSpecificEventsSP(CP, structs.CarParamsSP())

    for gear, expect_present in ((DRIVE, True), (PARK, False), (REVERSE, False), (NEUTRAL, False)):
      CS = structs.CarState.new_message()
      CS.gearShifter = gear
      events = Events()
      events.add(EventName.pcmEnable)
      ev.update(CS, events)
      assert events.has(EventName.pcmEnable) is expect_present, f"gear={gear}"

  def test_pause_mode_brake_plus_neutral_emits_lkas_disable_not_silent(self, monkeypatch):
    import openpilot.common.params as params_module
    from openpilot.sunnypilot.mads.helpers import MadsSteeringModeOnBrake

    class _PauseParams:
      def get(self, key, block=False, return_default=False):
        return MadsSteeringModeOnBrake.PAUSE if key == "MadsSteeringMode" else None

      def get_bool(self, key, block=False):
        return False

    monkeypatch.setattr(params_module, "Params", lambda: _PauseParams())
    CP = structs.CarParams.new_message()
    CP.brand = 'rivian'
    ev = CarSpecificEventsSP(CP, structs.CarParamsSP())

    cs_drive = structs.CarState.new_message()
    cs_drive.gearShifter = DRIVE
    cs_drive.brakePressed = True
    assert ev.update(cs_drive, Events()).has(EventNameSP.silentLkasDisable)

    cs_neutral = structs.CarState.new_message()
    cs_neutral.gearShifter = NEUTRAL
    cs_neutral.brakePressed = True
    out1 = ev.update(cs_neutral, Events())
    out2 = ev.update(cs_neutral, Events())
    assert out1.has(EventNameSP.lkasDisable) and not out1.has(EventNameSP.silentLkasDisable)
    assert out2.has(EventNameSP.lkasDisable) and not out2.has(EventNameSP.silentLkasDisable)
