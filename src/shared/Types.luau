--!strict

export type MatchPhase = "Lobby" | "Countdown" | "InProgress" | "Intermission"

export type WatchCommandType = "SummonCar" | "RecallCar" | "ActivateBoost" | "FireWeapon" | "ToggleShield"

export type Rarity = "Common" | "Uncommon" | "Rare" | "Epic" | "Legendary"

export type ElementTier = "Standard" | "Special"

export type ElementClass = "Starter" | "Advanced" | "Eclipse" | "Cosmic" | "Evolve"

export type ElementId =
	"Ice"
	| "Fire"
	| "Wind"
	| "Earth"
	| "Lightning"
	| "Water"
	| "Metal"
	| "Toxic"
	| "Nature"
	| "Shadow"
	| "Light"
	| "Gravity"
	| "Chrono"
	| "Void"

export type PartSlot = "Armor" | "Engine" | "Tires" | "Core"

export type CarBodyStyle =
	"AeroWedge"
	| "MuscleCoupe"
	| "GliderWing"
	| "HeavyBrawler"
	| "StealthBolt"
	| "HydroHull"
	| "IronRammer"
	| "HazardBuggy"
	| "OrganicThorn"
	| "PhantomBlade"
	| "PrismHyper"
	| "OrbitRing"
	| "ChronoRoadster"
	| "RiftSplit"

export type CarBlueprint = {
	Id: string,
	DisplayName: string,
	Element: ElementId,
	ElementClass: ElementClass,
	Tier: ElementTier,
	BodyStyle: CarBodyStyle,
	DodgeName: string,
	PrimaryColor: Color3,
	SecondaryColor: Color3,
	AccentColor: Color3,
	ChassisSize: Vector3,
	Description: string,
	ModelAssetFile: string?,
	EvolvesFrom: ElementId?,
}

export type PartBlueprint = {
	Id: string,
	DisplayName: string,
	Slot: PartSlot,
	Rarity: Rarity,
	BasePower: number,
	Tags: { string },
	VisualStyle: string,
	PrimaryColor: Color3,
	AccentColor: Color3,
	Description: string,
}

export type CarModLoadout = {
	CarId: string,
	Armor: string,
	Engine: string,
	Tires: string,
	Core: string,
}

export type CarPartIntegrity = {
	Armor: number,
	Engine: number,
	Core: number,
	Tires: number,
}

export type CarRuntimeState = {
	OwnerUserId: number,
	IsSummoned: boolean,
	Element: ElementId,
	Health: number,
	MaxHealth: number,
	BoostEnergy: number,
	MaxBoostEnergy: number,
	IsBoosting: boolean,
	ShieldActive: boolean,
	ShieldExpiresAt: number,
	Parts: CarPartIntegrity,
	Loadout: CarModLoadout,
}

export type MatchSnapshot = {
	Phase: MatchPhase,
	TimeRemaining: number,
	PlayerCount: number,
}

export type WatchCommandPayload = {
	Command: WatchCommandType,
	TargetUserId: number?,
}

export type CombatEventType = "Damage" | "Elimination"

export type CombatEventPayload = {
	EventType: CombatEventType,
	AttackerUserId: number,
	TargetUserId: number,
	Damage: number,
	RemainingHealth: number,
}

return {}
