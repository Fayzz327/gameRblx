--!strict

local Config = {
	Match = table.freeze({
		MinPlayers = 2,
		LobbyDuration = 10,
		CountdownDuration = 5,
		RoundDuration = 180,
		IntermissionDuration = 8,
	}),
	Vehicle = table.freeze({
		BaseMaxHealth = 100,
		BaseSpeed = 65,
		BoostSpeedMultiplier = 1.5,
		MaxBoostEnergy = 100,
		BoostCost = 35,
		BoostRegenPerSecond = 12,
		ShieldDuration = 4,
		WeaponBaseDamage = 20,
	}),
	Watch = table.freeze({
		Cooldowns = table.freeze({
			SummonCar = 2.0,
			RecallCar = 1.0,
			ActivateBoost = 3.0,
			FireWeapon = 0.75,
			ToggleShield = 8.0,
		}),
	}),
	DefaultLoadout = table.freeze({
		Chassis = "InterceptorV1",
		Weapon = "PlasmaTurret",
		Booster = "NitroCore",
		Armor = "CompositePlate",
	}),
}

return table.freeze(Config)
