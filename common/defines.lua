defines = {

start_date = '1936.1.1',
end_date = '1968.1.1',

land_combat = 'land_doctrine_practical',
naval_combat = 'naval_doctrine_practical',
air_combat = 'air_doctrine_practical',
bombing = 'air_doctrine_practical',

base_militia = 'militia_brigade',

country = {
	CORE_LOSE 				= 50,
	CORE_GAIN 				= 50,
	YEARS_OF_NATIONALISM 	= 20, -- Years of Nationalism
	YEARS_UNTIL_BROKEN 		= 1, -- Years until rebel held capital results in broken country.
	REBEL_ACCEPTANCE_MONTHS = 40,
	ELECTION_RANDOMNESS 	= 0.15,
	ELECTION_MINISTER_DISSENT_PENALTY = -0.1,
	MAX_NUMBER_OF_SPIES 	= 10,
	SPY_DETECTION_CHANCE 	= 0.1,
	SPY_MISSION_CHANGE_DAYS = 7,
	SPY_CONNECTION_DETECTION_CHANCE 	 = 0.5,
	SPY_BASE_CONNECTION_DETECTION_CHANCE = 0.5,
	SPY_UNIT_DETECTION_CHANCE 		= 0.5,
	SPY_INTEL_MISSION_BONUS 		= 0.5, -- % better when focusing on a field
	SPY_PARTY_ORGANIZATION_BOOST 	= 0.02,
	BASE_TECH_DECAY 				= -0.02, -- how many percent lost each month in tech categories.
	MAX_TECH_ABILITY				= 20,
	TECH_ABILITY_GAIN_DIVISOR		= 10,
	NUKE_UNITY_IMPACT	= 0.2,		-- impact from being nukes.
	MOBILIZE_THREAT_IMPACT = 1.5,	-- threat from when mobilizing.
	SPY_THREAT_INCREASE_ACTION = 0.05,	-- daily threat increase from spy action
	POPULARITIY_RANDOMNESS = 10,
	PARTY_POP_CHANGE_RATE = 10, -- Inversly affects how fast party popularity gets closer to organisation
	MOBILIZATION_BONUS_DAYS = 45, -- Number of days reinforcements benefit from mobilization
	NO_MISSION_SPY_DETECTION_MULTIPLIER = 0.1, -- The risk of being detected is multiplied with this number when not performing any missions
	DEMOBILIZATION_FACTOR = 1, -- The amount of manpower you get back from units when demobilizing.
	NUMBER_OF_VICTORY_CONDITIONS = 15, -- The number of victory conditions each faction needs to pick.
	VICTORY_CONDITIONS_TO_WIN = 12, -- The number of victory conditions each faction needs to win.
	PARTY_POPULARITY_CUTOFF = 0.1, -- limit when calculating cabinet positions
	COUP_CHANCE_PER_POSITION = 0.15,
	PEACETIME_MANPOWER_ROTATION_LOW_SUPPLY_FACTOR = 1.25, -- affects peacetime_manpower_rotation modifier due to low supplies.
	SPY_BASE_PRODUCTION_DETECTION_CHANCE = 0.5,
	SPY_COVERT_OPS_GAIN = 0.65, -- monthly gain per spy
	SPY_COVERT_OPS_MAX = 75,
	COUP_COVERT_OPS_COST = 30,
	ROUGH_COUNTRY_RUIN_EST_MODIFIER = 0.15, -- balance rough estimation of country in ruins (bombing damage to % estimation used in strat warfare window)
	TECHNOLOGY_YEAR_IMPACT = 2.5,
	TECH_ESPIONAGE_BASE_CHANCE = 4.3,
	TECH_ESPIONAGE_TECH_PICK_FACTOR = 0.6,
	SPY_MILITARY_INTEL_TIME_BASE = 32,
	MILITARY_ESPIONAGE_DETECTION_CHANCE = 0.6,
	MILITARY_ESPIONAGE_AT_BASE_CHANCE = 2,
	SPY_MILITARY_INTEL_LOCAL_TIME_BASE = 15
},

economy = {
	MAX_PROVINCE_SELL_PRICE 	= 2000,
	LEADERSHIP_TO_DIPLOMACY 	= 0.5,	 -- Leadership to Diplomatic Influence factor.
	IC_TO_MONEY 			= 0.09,
	IC_TO_CONSUMER_GOODS 		= 5,
	IC_TO_SUPPLIES 			= 9.5,
	CONVOY_BUILD_COST 		= 3,
	CONVOY_BUILD_TIME 		= 40,
	ESCORT_BUILD_COST 		= 3,
	ESCORT_BUILD_TIME 		= 90,
	LEADERSHIP_TO_SPIES 		= 0.12, -- was 0.05
	BUILDING_REPAIR_SPEED 		= 0.1,
	LEADERSHIP_TO_OFFICERS 		= 3.3,
	THREAT_FROM_CONVOYS_MODIFIER	= 0.1,
	CONVOY_CONSTRUCTION_SIZE 	= 10,
	MAX_DAILY_TRADE			= 100,
	CONVOY_PATH_LENGTH_MULT		= 0.33, -- Convoy path length effect on needed transports
	CONVOY_TRADE_WEIGHT_MULT	= 0.2,	 -- Trade route convoy effect on needed transports
	RESOURCE_TO_IC_COST			= 0.3,	 -- For calc IC from damage done to resources (for strat warfare overview)
	CARGO_TONS_SUNK_SCALE		= 800,
	LL_CONVOY_EFF_IMPACT		= 0.5, -- How much decreases efficiency when convoy is sunk. (f.ex. if impact is 25% and sunk only a half of total transports, then efficiency reduces by 12.5%)
	LL_CONVOY_EFF_REGAIN		= 0.02	 -- How much efficiency % regenerates every day.
},

military = {
	MAX_MANPOWER = 10,
	HISTORICAL_MODEL_MAX = 14, 	-- historical models max. The game builds this many for every unit type in every country, defined or not: at 30 that was 5.3 million objects and 244 MB of the 4 GB address space. The mod's highest model is 13.
	BASE_CHANCE_TO_AVOID_HIT = 88,	-- Base chance to avoid hit if defences left.
	CHANCE_TO_AVOID_HIT_AT_NO_DEF = 70,	-- chance to avoid hit if no defences left.
	RIVER_CROSSING_PENALTY = -0.8,	-- base river crossing penalty.
	AMPHIBIOUS_LANDING_PENALTY = -0.7,	-- amphibious landing penalty
	PARADROP_PENALTY = -0.7,	-- paradrop penalty
	MULTIPLE_COMBATS_PENALTY = 0.55,	-- multiple combat modifier
	ENVELOPMENT_PENALTY = 0.2,	-- envelopment penalty, for each direction.
	ENCIRCLED_PENALTY = 0.5,	-- for completely encircled units.
	DIG_IN_FACTOR = 0.02,	-- dig-in factor.
	COMBAT_SUPPLY_LACK_IMPACT = 0.35,	--combat penalty factor on lack of supplies.
	COMBAT_DISSENT_IMPACT = 1.5,	-- dissent modifier in combat.
	PRIDE_SUNK_DISSENT_IMPACT = 5,	-- Pride of the Fleet Sunk impact
	SUPPLY_TAX = 0.1,	-- supplies cost for moving through a province.
	PARTISAN_EFFECT_ON_SUPPLY_TAX = 0.04,
	SUPPLYPOOL_DAYS = 35,	-- days of supply.
	SUPPLY_SAME_AREA_DIST_CUTOFF = 3, -- No convoys to within this many provinces from the main supplier province
	PARASUPPLYPOOL_DAYS = 7, -- when paradropped
	RADAR_RANGE = 0.03,
	BASE_RADIO_STRENGTH = 10,
	EXP_GAIN_LAND = 0.2,	--was 0.55 unit/25 leader	is 0.55 unit/15.6 leader
	EXP_GAIN_NAVAL = 1.25,	--was 2.2 unit/100 leader	is 2.2 unit/62.5 leader
	EXP_GAIN_AIR = 1.25,	--was 2.2 unit/100 leader	is 2.2 unit/62.5 leader
	EXP_GAIN_DIV = 1.65,	--was 1.1
	EXP_GAIN_LEADER = 50,
	EXP_GAIN_CONVOY_MODIFIER = 0.1, -- general modifier for gained exp by convoy raiding.
	PRIDE_BONUS_EXP = 2,
	PRIDE_BASE_REDESIGNATION_DISSENT = 1,
	LAND_SPEED_MODIFIER = 0.05,
	NAVAL_SPEED_MODIFIER = 0.2,
	AIR_SPEED_MODIFIER = 0.1,
	MINIMUM_STRENGTH = 50,		--minimum strength of a land division at production. 50 = 5000 men.
	BRIGADES_IN_DIVISION = 7,	--number of allowed brigades in a division.
	COMBAT_LEADER_IMPACT = 0.06,
	COMBAT_MOVEMENT_SPEED = 0.01,
	COMBAT_PUSHBACK_DAMAGE = 0.7,
	COMBAT_PUSHBACK_CHANCE_FOR_DAMAGE = 35,	-- 10 = 10%
	UNIT_ATTACK_DELAY = 170,
	UNIT_ATTACK_DELAY_PERIOD = 12, -- if combat time below this attack delay scales downwards
	UNIT_ATTACK_DELAY_MODIFY = 10,
	PARATROOP_MISSION_DELAY = 120, 	-- Paratroops cannot make another attack drop before this many hours
	PARATROOP_DROP_ORG_MULT = 0.5, -- Paratroop org is multiplied with this after they have landed (and combat is over)
	PARATROOP_DROP_ORG_MULT_PLANE = 0.01, -- transport planes get their org multiplied with this after performing a mission
	PARATROOP_MISSION_ORG_REQ = 0.75, -- Paratroop brigades need at least this percent of max org to perform drops
	UNIT_DIGIN_CAP = 15,
	BOMB_STRATEGIC_RESOURCES_INFRA_FRACTION = 0.08, -- As Less infra as more damage causes bombing to supplies (this factor makes the difference more or less noticable)
	BOMB_STRATEGIC_RESOURCES = 0.12,
	BOMB_STRATEGIC_PRODUCTION = 0.02,
	BOMB_STRATEGIC_BUILDINGS = 0.02,
	BOMB_REGIMENT_DAMAGE_MODIFIER = 1, -- bombing ground units (damage modifier > 1 makes the bomb attack stronger) #was 0.3
	BOMB_SHIP_DAMAGE_MODIFIER = 0.8, -- bombing ships #was 0.8
	BOMB_WING_DAMAGE_MODIFIER = 40, -- bombing airplanes (on ground)
	OFFICER_COMBAT_LOSS = 0.034,
	AGGRESSIVE_ORGANISATION_LIMIT = 0.3,
	DEFENSIVE_ORGANISATION_LIMIT = 0.7,
	PASSIVE_ORGANISATION_LIMIT = 0.9,
	AGGRESSIVE_STRENGTH_LIMIT = 0.3,
	DEFENSIVE_STRENGTH_LIMIT = 0.7,
	PASSIVE_STRENGTH_LIMIT = 0.9,
	CAG_DUTY_MINIMUM_ORG_LIMIT = 0.4,
	LAND_COMBAT_THREAT_IMPACT = 0.025,
	NAVAL_COMBAT_THREAT_IMPACT = 0.005,
	AIR_COMBAT_THREAT_IMPACT = 0.005,
	BOMBING_THREAT_IMPACT = 0.005,
	LAND_DOCTRINE_INCREASE = 0.001,
	NAVAL_DOCTRINE_INCREASE = 0.01,
	AIR_DOCTRINE_INCREASE = 0.01,
	BOMBING_DOCTRINE_INCREASE = 0.01,
	COMBAT_DIFFICULTY_IMPACT = 0.15,
	BASE_COMBAT_WIDTH = 1800,
	ADDITIONAL_COMBAT_WIDTH = 400,
	RETREAT_PROGRESS = 1.2,
	BASE_NIGHT_PENALTY = -0.7,
	BASE_FORT_PENALTY = -0.23,
	BASE_STACKING_PENALTY = -0.025,
	RADAR_COMBAT_IMPACT = 0.05,
	COMBAT_EVENT_DURATION = 10,
	STRAT_RAIDER_FOUGHT_IMPACT = 0.2,
	STRAT_BOMBER_FOUGHT_IMPACT = 0.1,
	STRAT_BOMBER_NONCRIT_IMPACT_FRACTION = 0.25, --non cores affect unity less
	STRAT_AIR_RAIDER_FOUGHT_IMPACT = 0.02,
	STRAT_NO_ALLIES_HELP_PENALTY = -0.001,
	STRAT_ALLIES_HELP = 0.1,
	STRAT_BOMBING_PENALTY = -0.02,
	STRAT_CONVOY_DAMAGE = -0.5,
	LAND_COMBAT_ORG_DICE_SIZE = 7,
	LAND_COMBAT_STR_DICE_SIZE = 3,
	LAND_COMBAT_STR_ARMOR_ON_SOFT_DICE_SIZE = 4,
	LAND_COMBAT_ORG_ARMOR_ON_SOFT_DICE_SIZE = 7,
	LAND_COMBAT_STR_DAMAGE_MODIFIER = 0.16,
	LAND_COMBAT_ORG_DAMAGE_MODIFIER = 0.8,
	AIR_COMBAT_ORG_DICE_SIZE = 8,
	AIR_COMBAT_STR_DICE_SIZE = 4,
	AIR_COMBAT_CRITICAL_HIT_DAMAGE_MUL = 3.5,
	AIR_COMBAT_CRITICAL_HIT_DAMAGE_CHANCE = 1,
	AIR_COMBAT_ORG_DAMAGE_MODIFIER = 4,
	AIR_COMBAT_STR_DAMAGE_MODIFIER = 4.5,
	AIR_COMBAT_NAV_SURPRISE_CHANCE = 5, -- Chance of attacking naval bombers getting a surprise bonus (%)
	AIR_COMBAT_NAV_SURPRISE_BONUS = 10, -- Naval bomber surprise attack bonus
	AIR_COMBAT_NAV_SURPRISE_ROUNDS = 2, -- Combat rounds that the naval bomber surprise chance lasts
	AIR_COMBAT_CAG_ORG_DAMAGE_MOD = 1, -- ORG damage to CAGs is multiplied by this
	AIR_COMBAT_CAG_STR_DAMAGE_MOD = 1, -- STR damage to CAGs is multiplied by this
	NAVAL_COMBAT_ORG_DICE_SIZE = 3,
	NAVAL_COMBAT_STR_DICE_SIZE = 6,
	NAVAL_COMBAT_CRITICAL_HIT_DAMAGE_MUL = 20,
	NAVAL_COMBAT_CRITICAL_HIT_DAMAGE_CHANCE = 1,
	NAVAL_COMBAT_ORG_DAMAGE_MODIFIER = 0.2, -- Average damage is the same, but it will be more consistent with less randomness.
	NAVAL_COMBAT_STR_DAMAGE_MODIFIER = 0.2, -- Average Strength damage is a bit higher and there will be much more randomness in it!
	NAVAL_COMBAT_SUB_SURPRISE_CHANCE = 20, -- Chance of attacking subs getting a surprise bonus (%)
	NAVAL_COMBAT_SUB_SURPRISE_BONUS = 2.6, -- Sub surprise attack bonus
	NAVAL_COMBAT_SUB_SURPRISE_ROUNDS = 2, -- Combat rounds that the sub surprise chance lasts
	OPENHOI_NAVAL_COMBAT_SUB_SURPRISE_FREE_SUBS = 3, -- OpenHOI3 enhanced: attacking subs that cost the surprise chance nothing
	OPENHOI_NAVAL_COMBAT_SUB_SURPRISE_MIN = 2, -- OpenHOI3 enhanced: the least the surprise chance drops to
	-- OpenHOI3's enhanced engine alone: manoeuvre at sea, each rule a choice in common/openhoi_enhanced.txt.
	OPENHOI_NAVAL_SPEED_POSITIONING_PER_KNOT = 0.01, -- speed_positioning: positioning per knot the faster side's surface ships are faster
	OPENHOI_NAVAL_SPEED_POSITIONING_MAX = 0.1, -- speed_positioning: the most it gives
	OPENHOI_NAVAL_SCREEN_WITHDRAW_SHARE = 0.75, -- naval_roles: share of its reach a torpedo screen pulls back to once its torpedoes are spent
	OPENHOI_NAVAL_CAPITAL_HOLD_SHARE = 0.5, -- naval_roles: share of its reach a capital ship closes to (0.5 = the original's)
	OPENHOI_NAVAL_DAMAGE_SLOWDOWN = 0.5, -- damage_slows_ships: speed lost for all strength lost (half strength = 3/4 speed)
	OPENHOI_NAVAL_NIGHT_START_DISTANCE = 0.5, -- sighting_sets_distance: share of the distance a battle starts at by night
	OPENHOI_NAVAL_RADAR_START_DETECTION = 0.6, -- sighting_sets_distance: a fleet with a ship of this surface_detection sees at night (0 = never)
	OPENHOI_NAVAL_RAIN_START_DISTANCE = -0.5, -- sighting_sets_distance: what rain takes off the starting distance, as FIRINGRANGEMODIFIER
	OPENHOI_NAVAL_LEAST_START_DISTANCE = 0.25, -- sighting_sets_distance: the least share a battle starts at
	-- OpenHOI3's enhanced engine alone: torpedoes and armour at sea. A ship's openhoi_torpedo_attack,
	-- openhoi_torpedo_defence and openhoi_torpedo_distance, and its naval_ap_attack and naval_armor_value, are in its unit file
	-- and raised by technologies like any figure; these tune how they fight. 0 everywhere for now.
	OPENHOI_TORPEDO_ROUNDS = 3, -- rounds of a battle a ship may fire torpedoes in (0 = no limit)
	OPENHOI_TORPEDO_STR_DICE_SIZE = 4, -- strength die of a torpedo hit (0 = NAVAL_COMBAT_STR_DICE_SIZE)
	OPENHOI_TORPEDO_ORG_DICE_SIZE = 3, -- organisation die of a torpedo hit (0 = NAVAL_COMBAT_ORG_DICE_SIZE)
	OPENHOI_TORPEDO_CRITICAL_HIT_DAMAGE_CHANCE = 50, -- chance (%) of a torpedo's critical hit
	OPENHOI_TORPEDO_CRITICAL_HIT_DAMAGE_MUL = 30, -- what a torpedo's critical hit multiplies its strength damage by
	OPENHOI_TORPEDO_HULL_IGNORED = 0.7, -- share of the target's hull a torpedo ignores (0 to 1)
	OPENHOI_TORPEDO_BASE_CHANCE_TO_AVOID_HIT = 100, -- chance (%) a torpedo met by openhoi_torpedo_defence misses (without this line: BASE_CHANCE_TO_AVOID_HIT)
	OPENHOI_TORPEDO_CHANCE_TO_AVOID_HIT_AT_NO_DEF = 95, -- chance (%) any other torpedo misses (without this line: CHANCE_TO_AVOID_HIT_AT_NO_DEF)
	OPENHOI_SEA_ARMOR_DEFLECTION_STR = 0.85, -- share of a gun hit's strength damage armour stops, where naval_ap_attack < naval_armor_value
	OPENHOI_SEA_ARMOR_DEFLECTION_ORG = 0.95, -- the same for its organisation damage
	AIR_COMBAT_ON_BOMBING = -0.4,
	BASE_PROXIMITY_BONUS = 0.1,
	INTERCEPT_ATTACK_BONUS = 0.1,
	AIR_SUP_DEFEND_BONUS = 0.1,
	SHORE_BOMBARDMENT_MOD = -0.007,
	SHORE_BOMBARDMENT_CAP = -0.75,
	AIR_STACKING_PENALTY = -0.07,
	NAVAL_STACKING_PENALTY = -20,			-- OBSOLETE
	NAVAL_STACK_POS_HULL_LIMIT = 22,		-- Total Hull size up to this is fine before taking stacking penalty
	NAVAL_STACK_POS_PENALTY_HULL_MULT = 0.075, 	-- Every hull point above the limit gives this positioning penalty
	NAVAL_STACK_POS_PENALTY_MAX = 15, -- maximum possible penalty due to size/positioning
	AIR_STACKING_PENALTY_MAX = -2,
	STRAT_REDEP_BASE_SPEED = 20,
	STRAT_REDEP_SUPPLY_MOD = 0.6,
	STRAT_REDEP_ORG_LOSS = 0.1,
	AIR_RANK_1 = 7,
	AIR_RANK_2 = 10,
	AIR_RANK_3 = 13,
	AIR_RANK_4 = 19,
	NAVAL_RANK_1 = 12,
	NAVAL_RANK_2 = 16,
	NAVAL_RANK_3 = 20,
	NAVAL_RANK_4 = 24,
	RADIO_CORPS_LEADER_DISTANCE = 400,
	RADIO_ARMY_LEADER_DISTANCE = 600,
	RADIO_ARMYGROUP_LEADER_DISTANCE = 900,
	RADIO_THEATHRE_LEADER_DISTANCE = 2500,

	OWNED_AND_CONTROLLED_THROUGHPUT_CAP_BONUS = 3,
	INFRA_THROUGHPUT_IMPACT = 3.75,
	SURPRISE_BONUS = 0.33,
	STATIC_AA_SCALE = 15,
	AIR_SUPPLY_FACTOR = 0.25,
	UNIT_UPGRADE_COST = 0.3, -- was 0.5
	UNIT_UPGRADE_TIME = 0.4,
	UNIT_UPGRADE_PRACTICAL_MOD = 0.2, -- smaller value gives less practical on upgrade # was 0.7
	MAX_OFFICERS = 1.1, -- officer ratio max for bonus
	LOW_ORG_REGAIN_BONUS = 0.5,
	SPAWN_PARTISAN_LIMIT = 10,
	SPAWN_UNDERGROUND_LIMIT = 10,
	MAX_UNDERGROUND_DISTANCE = 1,
	UNDERGOUND_INITIAL_STRENGTH = 0.8,
	UNDERGROUND_STRENGTH_GAIN = 0.05,
	UNDERGROUND_DETECT_CHANCE = 2,
	UNDERGROUND_PARTISAN_STRENGTH = 1,
	UNDERGROUND_SPAWN_STRENGTH = 0.8,
	PARADROP_MIN_TIME = 2,
	NAVAL_INTERCEPTION_AFTER_ATTACK_FACTOR = 1.3,
	NAVAL_BASE_EFFICIENCY = 7, -- base throughput cap on ports
	AMPHIBIOUS_INVADE_SPEED_BASE = 0.7, -- every hour movement progress on amphibious invasion
	AMPHIBIOUS_INVADE_MOVEMENT_COST = 24, -- total progress cost of movement while amphibious invading
	AMPHIBIOUS_INVADE_ATTACK_LOW = 0.8, -- low and high cap of attack modifier scale. Scale interpolated by invasion progress.
	AMPHIBIOUS_INVADE_ATTACK_HIGH = 1.2,
	AMPHIBIOUS_INVADE_DEFEND_LOW = 1, -- low and high cap of defend modifier scale. Scale interpolated by invasion progress.
	AMPHIBIOUS_INVADE_DEFEND_HIGH = 1.2,
	AMPHIBIOUS_INVADE_LANDING_PENALTY_DECREASE = 2, -- scale of bonus that decreases "amphibious penalty" during combat, relative to invading transporter tech.
	LAND_COMBAT_STR_ARMOR_DEFLECTION_FACTOR = 0.7, -- damage reduction if armor outclassing enemy
	LAND_COMBAT_ORG_ARMOR_DEFLECTION_FACTOR = 0.8, -- damage reduction if armor outclassing enemy
	TACTIC_SWAP_FREQUENCEY = 24, -- hours of combat before tactics are automatically changed
	OPENHOI_NAVAL_TACTIC_SWAP_FREQUENCY = 4, -- hours of combat at sea before tactics are changed (OpenHOI3's enhanced mode)
	INITIATIVE_PICK_COUNTER_ADVANTAGE_FACTOR = 0.35, -- higher chance factor of picking a counter tactic if has initiative
	AGGRESSIVNESS_SELECTION_IMPACT = 0.5, -- effect of aggressivness slider on tactic selection
	SHIP_UPGRADE_SPEED_MOD = 2,
	AIR_UPGRADE_SPEED_MOD = 1.1,
	LAND_UPGRADE_SPEED_MOD = 0.6, --was 0.7
	CAG_STACKING_PENALTY = 0.2,
	CAG_SHIP_ATTACK_STR_BONUS = 1.75, -- attack bonus if CAG attacks ships who are busy in combat
	CAG_SHIP_ATTACK_ORG_BONUS = 1,
	NEW_LEADER_ORG_HIT = 0.3,
	-- The three below are read by OpenHOI3's enhanced engine alone; the original fetches its defines by name and
	-- never asks for them. How many land units a corps, an army and an army group may command. On the original
	-- BiceLib is given the same figure as G_BASE_COC_LIMIT (script/ai_globals.lua): keep the two in step.
	-- What raises them is at the end of common/triggered_modifiers.txt.
	OPENHOI_CORPS_UNIT_LIMIT = 4,
	OPENHOI_ARMY_UNIT_LIMIT = 4,
	OPENHOI_ARMY_GROUP_UNIT_LIMIT = 4,
	-- Whether a division of one brigade takes no place under its commander, and whether an AI country lends its
	-- units, are choices in common/openhoi_enhanced.txt (lone_brigade_takes_no_place, ai_lends_no_units) and no
	-- defines: a define holds a figure, a yes or no is named there.
	-- OpenHOI3's enhanced engine alone, and only with the choice sea_defence_counts (common/openhoi_enhanced.txt):
	-- the chance in a hundred that a ship avoids a shot its sea_defence meets. Every other shot at a ship is
	-- avoided at CHANCE_TO_AVOID_HIT_AT_NO_DEF, as all are on the original. Without this line the engine takes
	-- BASE_CHANCE_TO_AVOID_HIT, the land's, which is the same 88 today: this one moves the sea alone.
	OPENHOI_SEA_CHANCE_TO_AVOID_HIT = 88,
	-- OpenHOI3's enhanced engine alone: what a port strike's hit on a ship is multiplied by, on top of
	-- BOMB_SHIP_DAMAGE_MODIFIER. Naval strikes and air raids on convoys are not touched. Without this line: 1.
	OPENHOI_PORT_STRIKE_SHIP_DAMAGE_MODIFIER = 2,
	-- OpenHOI3's enhanced engine alone, with the choice port_strike_surprise (common/openhoi_enhanced.txt): a port
	-- strike from carriers the port's holder does not see rolls this chance (%) in its first hour, and on a win every
	-- wing's attack gets the bonus for the first so many hours. Without these lines: AIR_COMBAT_NAV_SURPRISE_*.
	OPENHOI_PORT_STRIKE_SURPRISE_CHANCE = 25,
	OPENHOI_PORT_STRIKE_SURPRISE_BONUS = 1,
	OPENHOI_PORT_STRIKE_SURPRISE_ROUNDS = 2,
	-- The share of that chance land-based bombers roll at, only where no radar of the bombed side covers the port.
	-- Without this line: a quarter.
	OPENHOI_PORT_STRIKE_LAND_SURPRISE_SHARE = 0.25
},

diplomacy = {
	WARDEC_BELIGERENCY = 25,
	WARDEC_WAR_DIPLOMACY_HIT = 100,
	WARDEC_INFLUENCE_COST = 0,
	JOIN_ALLIANCE_INFLUENCE_COST = 2,
	LEAVE_ALLIANCE_INFLUENCE_COST = 1,
	GUARANTEE_INFLUENCE_COST = 3,
	REVOKE_GUARANTEE_INFLUENCE_COST = 1,
	CALLALLY_INFLUENCE_COST = 1,
	NAP_INFLUENCE_COST = 5,
	PURCHASE_INFLUENCE_COST = 0,
	EMBARGO_INFLUENCE_COST = 3,
	MILACCESS_INFLUENCE_COST = 1,
	INFLUENCE_INFLUENCE_COST = 0.5,
	RELATION_INFLUENCE_COST = 1,
	JOINBLOCK_INFLUENCE_COST = 5,
	ALLIANCE_NEUTRALITY_LIMIT = 25,
	ALLIANCE_RELATION_CHANGE = 15,
	ALLIANCE_REJECT_RELATION_CHANGE = -50,
	GUARANTEE_NEUTRALITY_LIMIT = 60,
	NAP_RELATION_CHANGE = 50,
	LEAVE_NAP_RELATION_CHANGE = -30,
	NAP_JOIN_INFLUENCE_COST = 5,
	NAP_REJECT_RELATION_CHANGE = -20,
	LEAVE_NAP_INFLUENCE_COST = 1,
	LEAVE_NAP_THREAT_COST = 5,
	MILACC_ACCEPT_RELATION_CHANGE = 10,
	MILACC_DECLINE_RELATION_CHANGE = -10,
	MILACC_CANCEL_RELATION_CHANGE = -20,
	REVOKE_GUARANTEE_RELATION_CHANGE = -20,
	DAYS_OF_INFLUENCE_RELATION_CHANGE = -1,
	DAYS_OF_ALIGN_RELATION_CHANGE = -1,
	ALIGN_INFLUENCE_COST = 1,
	EMBARGO_RELATION_CHANGE = -200,
	EMBARGO_NETRALITY = 50,
	EMBARGO_THREAT_COST = 1,
	JOIN_FACTION_INFLUENCE_COST = 2,
	INVITE_FACTION_INFLUENCE_COST = 1,
	JOIN_FACTION_NEUTRALITY = 15,
	INVITE_FACTION_NEUTRALITY = 15,
	TRADE_RELATION_CHANGES = 10,
	TRADE_INFLUENCE_COST = 1,
	TRADE_CANCEL_INFLUENCE_COST = 0,
	TRADE_CANCEL_RELATION_COST = 10,
	EXPEDITION_INFLUENCE_COST = 0,
	EXPEDITION_RETURN_TIME = 1,
	EXPEDITION_RECLAIM_TIME = 1,
	LICENCE_INFLUENCE_COST = 1,
	ALLOW_DEBT_INFLUENCE_COST = 1,
	REVOKE_DEBT_INFLUENCE_COST = 1,
	YEARS_TO_REPAY_DEBT = 50,
	INFLUENCE_UPKEEP = 1,
	REGULAR_CONSTRUCTION_THREAT_IMPACT = 0.035,
	NEUT_INCREASE_DIFF_CONTINENT = 20,
	NEUT_REDUCTION_AT_CLAIMS = 20,
	SHARE_TECH_INFLUENCE_COST = 1,
	SHARE_TECH_LEADERSHIP_COST = 1,
	NAP_EXPIRY_MONTHS = 21,				-- NAPs expire after this many months
	NAP_UNBREAKABLE_MONTHS = 10,			-- NAPS cannot be broken for this many months
	NAP_FORCE_BALANCE_RULE_MONTHS = 3,		-- The NAP border force balance rule changes with this interval
	NAP_BREAK_FORCE_BALANCE_1 = 3,		-- 3-1 brigades along the border required to break NAP
	NAP_BREAK_FORCE_BALANCE_2 = 1.5,		-- 1.5-1 brigades along the border required to break NAP
	NAP_BREAK_FORCE_BALANCE_3 = 0.5,		-- 1-1 brigades along the border required to break NAP
	NAP_EXPIRY_ALERT_MONTHS_AHEAD = 3, -- That many months ahead the alert will appear.
	WARGOAL_ADD_COOLDOWN = 1, -- 1 month
	LEND_LEASE_NEUTRALITY_LIMIT = 70,
	LEND_LEASE_MAX_IC_LOW = 0.05,	-- bounds of % of our IC that we can share with LL. Interpolated by current neutrality vs LEND_LEASE_NEUTRALITY_LIMIT aspect.
	LEND_LEASE_MAX_IC_HIGH = 0.9
	-- OpenHOI3's enhanced engine alone: whether a month of peace hands war exhaustion to neutrality is the choice
	-- no_exhaustion_to_neutrality in common/openhoi_enhanced.txt, and no define.
},

alignment = {
	ALIGNMENT_INTERVAL = 24,
	RELATION_WEIGHT = 0.07,
	IDEOLOGY_WEIGHT = 4,
	PROXIMITY_WEIGHT = 0.06,
	REVANCHISM_WEIGHT = 1,
	THREAT_WEIGHT = 0.2,
	REPULSION_WEIGHT = 0.03,
	FACTION_JOIN_DIST = 25,
	FACTION_STRAT_BONUS_DIST = 100,
	FACTION_THREAT_DIST = 400,
	WAR_THREAT = 1.5,
	LARGE_COUNTRY_IC = 300, -- used to scale threat impact with country IC
	REPULSION_IC_FACTOR = 9	-- If a country is of another ideology, the repulsion factor is modified by this value times its max IC, divided by the faction IC
},

map = {
	SUEZ = 11381,
	SUEZ_BLOCKER = 5612,
	PANAMA = 11383,
	PANAMA_BLOCKER = 7717,
	BALTIC = 10517,
	BALTIC_BLOCKER = 1740,
	BLACKSEA = 11382,
	BLACKSEA_BLOCKER = 4503,
	GIBRALTAR = 10559,
	GIBRALTAR_BLOCKER = 5191,
	WHITESEA = 10529,
	WHITESEA_BLOCKER = 171
},

weather = {
	PRESSUREMIN 			= 870,
	PRESSUREMAX 			= 1090,
	PRESSUREDEFAULT 		= 1013,
	PRESSURESTEP			= 5,
	PRESSUREREDUCTION		= 2,
	PRESSUREPROPAGATION 	= 10,
	PRESSURETHRESHOLD 		= 300,
	MAXHUMIDITY 			= 100,
	MINHUMIDITY 			= 0,
	MAXFROMEACHPRESSURE 	= 8,
	HIGHTEMPERATUREATTRITIONTHRESHOLD 	= 40,
	LOWTEMPERATUREATTRITIONTHRESHOLD 	= -5, -- was -10
	WINDATTRITIONTHRESHOLD 				= 30,
	CLOUDCOVERAGETEMPERATUREDROP 		= 8,
	LANDRAINIMPACTMODIFIER				= 0.005,
	LANDRAINIMPACTCAP 					= 0.45,
	LANDLOWTEMPERATURETHRESHOLD 		= 5, -- was -1
	LANDLOWTEMPERATUREIMPACT			= 0.8,
	LANDHIGHTEMPERATURETHRESHOLD 		= 27,
	LANDHIGHTEMPERATUREIMPACT 			= 0.6,
	AIRLOWTEMPERATURETHRESHOLD 			= -25,
	AIRLOWTEMPERATUREIMPACT 			= 0.2,
	AIRHIGHTEMPERATURETHRESHOLD 		= 45,
	AIRHIGHTEMPERATUREIMPACT 			= 0.2,
	AIRWINDSPEEDMODIFIER 				= 0.025,
	AIRCLOUDMODIFIER 					= 0.35,
	AIRRAINMODIFIER 					= 0.05,
	BOMBLOWTEMPERATURETHRESHOLD 		= -25,
	BOMBLOWTEMPERATUREIMPACT 			= 0.25,
	BOMBHIGHTEMPERATURETHRESHOLD 		= 40,
	BOMBHIGHTEMPERATUREIMPACT 			= 0.2,
	BOMBWINDSPEEDMODIFIER 				= 0.025,
	BOMBCLOUDMODIFIER 					= 0.55,
	BOMBRAINMODIFIER 					= 0.08,
	NAVALWINDSPEEDMODIFIER 				= 0.001,
	NAVALRAINMODIFIER 					= 0.55,
	MUDDYNESSMOVEMENTMODIFIER 			= -0.75,	--Works like a gradient
	COLDMOVEMENTMODIFIER				= -0.5,	--Works as On/Off
	HOURLYFROZENINCREASE 				= 0.075,
	HOURLYTHAW 							= 0.025,
	TEMPERATURECHANGESPEED 				= 0.075,
	WEATHERMOVEMENTDELAY 				= 2,
	LOWPRESSUREBASE 					= 100,
	LOWPRESSUREOFFSET 					= 100,
	ALLOWEDTOFLYTHRESHOLD 				= 0.7,
	SPOTTINGCLOUDMODIFIER 				= 0.2,
	SPOTTINGRAINMODIFIER 				= 0.2,
	MUDDYNESSSUPPLYTAXMODIFIER			= 0.9,
	FIRINGRANGEMODIFIER					= -0.5,
	GFX_RAINIMPACT_LIMIT				= 0.1,
	GFX_RAIN_LIMIT						= 0.1,
	GFX_SNOW_LIMIT						= 0.1,
	GFX_STORM_LIMIT						= 15,
	GFX_SNOW_STORM_LIMIT				= 15,
	GFX_PARTIAL_CLOUD_LIMIT				= 0.3,
	GFX_CLOUD_LIMIT						= 0.8,
	INITIAL_SIMULATION_HOURS_AHEAD		= 96 -- (24*4) 4 days ahead - reducing it may improve loading time a bit, but worse weather precision at startup
},

goods_cost = {
	SUPPLIES 		= 0.6,
	FUEL 			= 1.5,
	MONEY 			= 0,
	CRUDE_OIL 		= 1.5,
	METAL 			= 0.2,
	ENERGY 			= 0.1,
	RARE_MATERIALS 	= 1.8
}

}