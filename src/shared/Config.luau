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
		SpawnDistanceFromMaster = 10,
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
	RarityPower = table.freeze({
		Common = 12,
		Uncommon = 16,
		Rare = 22,
		Epic = 30,
		Legendary = 44,
	}),
	RarityColors = table.freeze({
		Common = Color3.fromRGB(160, 174, 192),
		Uncommon = Color3.fromRGB(56, 211, 108),
		Rare = Color3.fromRGB(56, 189, 248),
		Epic = Color3.fromRGB(168, 85, 247),
		Legendary = Color3.fromRGB(245, 158, 11),
	}),
	DefaultLoadout = table.freeze({
		CarId = "FireCar",
		Armor = "SteelBumper",
		Engine = "InlineTwin",
		Tires = "StreetGrip",
		Core = "StandardCell",
	}),
	Map = table.freeze({
		EnabledOnStartup = true,
		Origin = Vector3.new(0, 0, 0),
	}),
	Showroom = table.freeze({
		EnabledOnStartup = true,
		Origin = Vector3.new(210, 0.5, -40),
	}),
}

return table.freeze(Config)
