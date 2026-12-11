--!strict

export type MatchPhase = "Lobby" | "Countdown" | "InProgress" | "Intermission"

export type WatchCommandType = "SummonCar" | "RecallCar" | "ActivateBoost" | "FireWeapon" | "ToggleShield"

export type CarModLoadout = {
	Chassis: string,
	Weapon: string,
	Booster: string,
	Armor: string,
}

export type CarRuntimeState = {
	OwnerUserId: number,
	IsSummoned: boolean,
	Health: number,
	MaxHealth: number,
	BoostEnergy: number,
	MaxBoostEnergy: number,
	IsBoosting: boolean,
	ShieldActive: boolean,
	ShieldExpiresAt: number,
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
