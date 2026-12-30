import Cycle
import Drive

/-! The half-selected cell in any column held at two high targets. -/
namespace Write.Instance
variable {R : Type} [LE R] [Add R] {a : Axis R}
open Write.Drive

-- HALF DATA
def halfCell : Int := 1804894
def halfDrain : Int := 216808
def bothPort : Port := ⟨412833, 939617, -1, 1967452, 0, 0, 0, 0⟩
def halfSet : Level := entries [4406900, -1435265, -2113202, 3673034, 814460, 814460, 192945, 192945, -1762677, 4005653, -1717584, 4047802, 2684607, -493929, -1087474, 1891301, 1965057, -103039, -627765, 1106705, -1605026, 4018037, -2222075, 3831012]
def halfBand : Bounds := ⟨610, 400⟩
def bothHigh : Layer := ⟨halfSet, halfSet, entries [-23126, -23491, -16223, -20977, -6506, -6506, -11742, -11742, -20206, -5323, -9581, -6979, -12415, -43373, -22107, -8378, -5292, -11802, -5645, -9811, -10087, -7764, -6073, -5426]⟩
def hset1 : Level := entries [4406870, -1681147, -2271536, 3556767, 724583, 724583, 102002, 102002, -2018328, 3956142, -1958319, 4012025, 2684568, -647256, -1206497, 1790080, 1931651, -202796, -721610, 1016554, -1842284, 4015787, -2444871, 3754178]
def hr1 : Layer := ⟨halfSet, hset1, entries [-23126, -250932, -163384, -121317, -94927, -94927, -98256, -98256, -262271, -61705, -245785, -48830, -32902, -158377, -126075, -106271, -38456, -104807, -98895, -96680, -242308, -7300, -227846, -81884]⟩
def hset2 : Level := entries [4389013, -1902837, -2458175, 3483404, 689219, 689219, 35661, 35661, -2227048, 3931097, -2169413, 3986218, 2684568, -777781, -1318212, 1752409, 1911919, -293751, -809855, 978384, -2067126, 4010322, -2654284, 3726293]
def hr2 : Layer := ⟨hset1, hset2, entries [-22907, -226740, -191689, -78413, -48268, -48268, -77054, -77054, -213770, -30095, -216144, -30857, -41977, -135575, -116765, -74475, -24782, -96005, -93295, -43873, -235876, -10515, -220160, -60534]⟩
def hset3 : Level := entries [4369153, -2102637, -2658292, 3452453, 667595, 667595, -18663, -18663, -2400903, 3916787, -2353345, 3978157, 2684568, -883850, -1436880, 1720873, 1902564, -362065, -904957, 955223, -2249846, 4002155, -2838262, 3701367]
def hr3 : Layer := ⟨hset2, hset3, entries [-47965, -204850, -205167, -36001, -26674, -26674, -59374, -59374, -178905, -28411, -189446, -13111, -41977, -134252, -123718, -36586, -21547, -73364, -100152, -33630, -187770, -13217, -189028, -29976]⟩
def hset4 : Level := entries [4351519, -2253749, -2840759, 3448194, 658528, 658528, -65789, -65789, -2544366, 3914083, -2489884, 3966396, 2684568, -962981, -1546880, 1720407, 1899826, -408354, -985329, 949267, -2398384, 3993988, -2986544, 3682689]
def hr4 : Layer := ⟨hset3, hset4, entries [-22684, -159862, -187517, -36001, -14117, -14117, -55810, -55810, -152732, -7754, -141589, -16811, -41977, -84181, -115050, -36586, -7788, -51339, -85422, -16360, -161983, -13217, -153332, -23728]⟩
def hset5 : Level := entries [4334104, -2360839, -3004289, 3448194, 657640, 657640, -101142, -101142, -2675833, 3901093, -2616004, 3954635, 2676546, -1036935, -1648461, 1715612, 1898656, -442893, -1062909, 946654, -2524036, 3985821, -3108714, 3677135]
def hr5 : Layer := ⟨hset4, hset5, entries [-22465, -135461, -168580, -36001, -14117, -14117, -43000, -43000, -140528, -18040, -139367, -16811, -13072, -79004, -114329, -36586, -7788, -39589, -82630, -7663, -130702, -13217, -127220, -23728]⟩
def hset6 : Level := entries [4317669, -2452182, -3127228, 3425925, 648573, 648573, -133120, -133120, -2777895, 3888103, -2712263, 3942874, 2668524, -1080441, -1721767, 1715612, 1895918, -467599, -1117901, 944041, -2617180, 3982632, -3200950, 3677135]
def hr6 : Layer := ⟨hset5, hset6, entries [-22248, -104733, -141154, -35750, -14117, -14117, -37028, -37028, -107112, -18040, -105352, -16811, -13072, -65217, -100460, -42458, -7788, -31704, -60042, -7663, -98194, -13217, -97286, -23728]⟩
def releaseSteps : List Layer := [hr1, hr2, hr3, hr4, hr5, hr6]
theorem bridgeTime : releaseSteps.length + 55 ≤ 65 := by decide +kernel
-- END DATA

theorem halfStart : Weaker idle halfSet := fits_sound (by decide +kernel)
theorem halfPass : bothHigh.Pass 5000 := sound (by decide +kernel)
theorem halfSign : halfBand.Good := by unfold Bounds.Good; decide +kernel
theorem bridge : Plan halfSet releaseSteps memory := verified (by decide +kernel)

theorem otherPort : 0 < halfCell ∧ 0 < 90000000 + 64*halfDrain ∧
    Good bothPort 8 ∧ cHi * 17 + cost bothPort <
    1000 * 15 * (current - load bothPort magnitude) := by
  unfold Good
  decide +kernel

/-- At deselection the same state, with its memories, starts the bridge
to the common 55-step recovery. The endpoint is ready for any role. -/
theorem halfSelected (s : Segment a bothHigh 50000 5000)
    {u v y : State R} (init : Inside a idle (s.x s.start)) (audit : s.Audit)
    (cover : ∀ t, s.dom t → ∀ r, s.occurs t r → r.kept 50000 halfSet → halfBand.Covers r)
    (off : Path a (s.x s.stop) releaseSteps u)
    (early : Path a u partA v) (late : Path a v partB y) :
    Inside a idle y ∧ ∀ t, s.dom t → ∃ r, s.occurs t r ∧ Bit r := by
  have start := enlarge init halfStart
  have last := s.transfer halfPass audit start
  have entry := along off bridge last
  exact ⟨along late checksCoolB (along early checksCoolA entry),
         protectedBit s halfPass audit start halfSign cover⟩

#print axioms halfSelected
#print axioms otherPort
end Write.Instance
