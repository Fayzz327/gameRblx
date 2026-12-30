--!strict

local RunService = game:GetService("RunService")

local Types = require(script.Parent:WaitForChild("Types"))

local PlaceConfig = {}

-- Fill these with your published Roblox Sub-Place IDs from Asset Manager -> Places.
-- When left as 0 (or running locally in Roblox Studio), StudioRole is used automatically.
PlaceConfig.PlaceIds = table.freeze({
	Hub = 0,
	PvPArena = 0,
	PvEFarming = 0,
})

-- Change this to "Hub", "PvPArena", or "PvEFarming" to playtest any single Place in Studio!
PlaceConfig.StudioRole = "Hub" :: Types.ServerRole

-- When true in Studio, builds the active StudioRole at (0,0,0) AND also spawns the other
-- two maps at distant showcase coordinates so you can inspect all 3 maps in one Studio run.
PlaceConfig.StudioBuildAllMaps = false

PlaceConfig.StudioOrigins = table.freeze({
	Hub = Vector3.new(0, 0, 0),
	PvPArena = Vector3.new(0, 0, -520),
	PvEFarming = Vector3.new(520, 0, 0),
})

PlaceConfig.FarmingZones = table.freeze({
	table.freeze({
		Tier = 1,
		Id = "StreetOutskirts",
		DisplayName = "Street Outskirts",
		MinLevel = 1,
		RecommendedMinLevel = 1,
		RecommendedMaxLevel = 9,
		AccentColor = Color3.fromRGB(56, 189, 248),
		Description = "Lintasan latihan kota siang hari — NPC Minion Aura Jahat (Common-Uncommon drop).",
	}),
	table.freeze({
		Tier = 2,
		Id = "NeonIndustrial",
		DisplayName = "Neon Industrial",
		MinLevel = 10,
		RecommendedMinLevel = 10,
		RecommendedMaxLevel = 24,
		AccentColor = Color3.fromRGB(245, 158, 11),
		Description = "Zona industri baja & kontainer — NPC Elite + Mini-Boss (Uncommon-Rare & Evolution Shard).",
	}),
	table.freeze({
		Tier = 3,
		Id = "CorruptedHighway",
		DisplayName = "Corrupted Highway",
		MinLevel = 25,
		RecommendedMinLevel = 25,
		RecommendedMaxLevel = 49,
		AccentColor = Color3.fromRGB(239, 68, 68),
		Description = "Jalan layang retak beraura gelap — Elite Elemental + Boss (Rare-Epic & Evolution Core).",
	}),
	table.freeze({
		Tier = 4,
		Id = "AbyssalCitadel",
		DisplayName = "Abyssal Citadel",
		MinLevel = 50,
		RecommendedMinLevel = 50,
		RecommendedMaxLevel = 100,
		AccentColor = Color3.fromRGB(168, 85, 247),
		Description = "Kastil kosmik puncak — Apex Boss Eclipse/Cosmic (peluang Legendary & misi Lucky Spin).",
	}),
} :: { Types.FarmingZoneDef })

function PlaceConfig.GetCurrentRole(): Types.ServerRole
	local placeId = game.PlaceId
	if placeId ~= 0 then
		if placeId == PlaceConfig.PlaceIds.PvPArena then
			return "PvPArena"
		elseif placeId == PlaceConfig.PlaceIds.PvEFarming then
			return "PvEFarming"
		elseif placeId == PlaceConfig.PlaceIds.Hub then
			return "Hub"
		end
	end

	if RunService:IsStudio() then
		return PlaceConfig.StudioRole
	end

	return "Hub"
end

function PlaceConfig.GetFarmingZone(tier: number): Types.FarmingZoneDef?
	for _, zone in ipairs(PlaceConfig.FarmingZones) do
		if zone.Tier == tier then
			return zone
		end
	end
	return nil
end

function PlaceConfig.CanEnterFarmingZone(accountLevel: number, tier: number): (boolean, Types.FarmingZoneDef?)
	local zone = PlaceConfig.GetFarmingZone(tier)
	if not zone then
		return false, nil
	end
	return accountLevel >= zone.MinLevel, zone
end

return table.freeze(PlaceConfig)
