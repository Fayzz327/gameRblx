--!strict

local Config = require(script.Parent.Parent:WaitForChild("Config"))
local Types = require(script.Parent.Parent:WaitForChild("Types"))

local PartCatalog = {}

local rarityPower = Config.RarityPower

local orderedParts: { Types.PartBlueprint } = {
	-- ARMOR (5 Rarities)
	table.freeze({
		Id = "SteelBumper",
		DisplayName = "Bumper Baja Standar",
		Slot = "Armor",
		Rarity = "Common",
		BasePower = rarityPower.Common,
		Tags = table.freeze({ "Balanced", "Metal" }),
		VisualStyle = "SteelBumper",
		PrimaryColor = Color3.fromRGB(148, 163, 184),
		AccentColor = Color3.fromRGB(203, 213, 225),
		Description = "Bumper baja datar serbaguna dengan pelindung sudut dasar.",
	}),
	table.freeze({
		Id = "BullbarRam",
		DisplayName = "Ram Tanduk Baja",
		Slot = "Armor",
		Rarity = "Uncommon",
		BasePower = rarityPower.Uncommon,
		Tags = table.freeze({ "Heavy", "Earth", "Metal" }),
		VisualStyle = "BullbarRam",
		PrimaryColor = Color3.fromRGB(100, 116, 139),
		AccentColor = Color3.fromRGB(74, 222, 128),
		Description = "Tanduk tabrak ganda untuk memperkuat momentum ramming.",
	}),
	table.freeze({
		Id = "AeroSplitter",
		DisplayName = "Splitter Aero Tajam",
		Slot = "Armor",
		Rarity = "Rare",
		BasePower = rarityPower.Rare,
		Tags = table.freeze({ "Drift", "Wind", "Ice" }),
		VisualStyle = "AeroSplitter",
		PrimaryColor = Color3.fromRGB(30, 41, 59),
		AccentColor = Color3.fromRGB(56, 189, 248),
		Description = "Splitter rendah dengan sayap canard samping penstabil drift.",
	}),
	table.freeze({
		Id = "SpikedJuggernaut",
		DisplayName = "Tameng Duri Juggernaut",
		Slot = "Armor",
		Rarity = "Epic",
		BasePower = rarityPower.Epic,
		Tags = table.freeze({ "Heavy", "Fire", "Earth", "Toxic" }),
		VisualStyle = "SpikedJuggernaut",
		PrimaryColor = Color3.fromRGB(63, 63, 70),
		AccentColor = Color3.fromRGB(192, 132, 252),
		Description = "Moncong lapis baja lebar lengkap dengan duri energi pemecah pertahanan.",
	}),
	table.freeze({
		Id = "AegisPrismGuard",
		DisplayName = "Pelindung Prisma Aegis",
		Slot = "Armor",
		Rarity = "Legendary",
		BasePower = rarityPower.Legendary,
		Tags = table.freeze({ "Burst", "Light", "Void", "Chrono" }),
		VisualStyle = "AegisPrismGuard",
		PrimaryColor = Color3.fromRGB(241, 245, 249),
		AccentColor = Color3.fromRGB(245, 158, 11),
		Description = "Pelat perisai prisma melayang dengan proyektor energi depan.",
	}),

	-- ENGINE (5 Rarities)
	table.freeze({
		Id = "InlineTwin",
		DisplayName = "Mesin Inline Dasar",
		Slot = "Engine",
		Rarity = "Common",
		BasePower = rarityPower.Common,
		Tags = table.freeze({ "Balanced" }),
		VisualStyle = "InlineTwin",
		PrimaryColor = Color3.fromRGB(120, 130, 145),
		AccentColor = Color3.fromRGB(203, 213, 225),
		Description = "Blok mesin kompak berknalpot ganda yang stabil.",
	}),
	table.freeze({
		Id = "DriftTurbo",
		DisplayName = "Turbo Drift Ringan",
		Slot = "Engine",
		Rarity = "Uncommon",
		BasePower = rarityPower.Uncommon,
		Tags = table.freeze({ "Drift", "Ice", "Wind" }),
		VisualStyle = "DriftTurbo",
		PrimaryColor = Color3.fromRGB(51, 65, 85),
		AccentColor = Color3.fromRGB(56, 211, 108),
		Description = "Intake turbo ringan dengan knalpot miring responsif saat keluar tikungan.",
	}),
	table.freeze({
		Id = "V8Supercharger",
		DisplayName = "Supercharger V8",
		Slot = "Engine",
		Rarity = "Rare",
		BasePower = rarityPower.Rare,
		Tags = table.freeze({ "Heavy", "Fire", "Metal" }),
		VisualStyle = "V8Supercharger",
		PrimaryColor = Color3.fromRGB(71, 85, 105),
		AccentColor = Color3.fromRGB(56, 189, 248),
		Description = "Blower V8 terbuka dengan 4 pipa samping untuk torsi tabrakan tinggi.",
	}),
	table.freeze({
		Id = "TwinCryoTurbine",
		DisplayName = "Turbin Ganda Elemental",
		Slot = "Engine",
		Rarity = "Epic",
		BasePower = rarityPower.Epic,
		Tags = table.freeze({ "Burst", "Ice", "Water", "Lightning" }),
		VisualStyle = "TwinCryoTurbine",
		PrimaryColor = Color3.fromRGB(30, 41, 59),
		AccentColor = Color3.fromRGB(168, 85, 247),
		Description = "Sepasang mesin turbin jet elemental dengan cincin afterburner.",
	}),
	table.freeze({
		Id = "SingularityThruster",
		DisplayName = "Pendorong Singularitas",
		Slot = "Engine",
		Rarity = "Legendary",
		BasePower = rarityPower.Legendary,
		Tags = table.freeze({ "Burst", "Gravity", "Void", "Chrono" }),
		VisualStyle = "SingularityThruster",
		PrimaryColor = Color3.fromRGB(15, 23, 42),
		AccentColor = Color3.fromRGB(245, 158, 11),
		Description = "Tiga nosel plasma berbingkai cincin propulsi melayang berdaya penuh.",
	}),

	-- TIRES (5 Rarities)
	table.freeze({
		Id = "StreetGrip",
		DisplayName = "Ban Jalanan Standar",
		Slot = "Tires",
		Rarity = "Common",
		BasePower = rarityPower.Common,
		Tags = table.freeze({ "Balanced" }),
		VisualStyle = "StreetGrip",
		PrimaryColor = Color3.fromRGB(39, 39, 42),
		AccentColor = Color3.fromRGB(180, 190, 205),
		Description = "Ban karet standar dengan traksi seimbang di permukaan arena.",
	}),
	table.freeze({
		Id = "DriftSlicks",
		DisplayName = "Ban Drift Licin",
		Slot = "Tires",
		Rarity = "Uncommon",
		BasePower = rarityPower.Uncommon,
		Tags = table.freeze({ "Drift", "Ice", "Lightning" }),
		VisualStyle = "DriftSlicks",
		PrimaryColor = Color3.fromRGB(24, 24, 27),
		AccentColor = Color3.fromRGB(56, 211, 108),
		Description = "Ban slick lebar bervelg neon untuk sudut drift tajam & isi gauge cepat.",
	}),
	table.freeze({
		Id = "TerraClawTreads",
		DisplayName = "Ban Offroad Cakar",
		Slot = "Tires",
		Rarity = "Rare",
		BasePower = rarityPower.Rare,
		Tags = table.freeze({ "Heavy", "Earth", "Nature" }),
		VisualStyle = "TerraClawTreads",
		PrimaryColor = Color3.fromRGB(41, 37, 36),
		AccentColor = Color3.fromRGB(56, 189, 248),
		Description = "Ban bergerigi tebal tahan medan es licin maupun lumpur berat.",
	}),
	table.freeze({
		Id = "HydroAeroBlades",
		DisplayName = "Roda Bilah Aero-Hydro",
		Slot = "Tires",
		Rarity = "Epic",
		BasePower = rarityPower.Epic,
		Tags = table.freeze({ "Drift", "Wind", "Water", "Toxic" }),
		VisualStyle = "HydroAeroBlades",
		PrimaryColor = Color3.fromRGB(30, 41, 59),
		AccentColor = Color3.fromRGB(168, 85, 247),
		Description = "Roda turbin bersirip yang menjaga kendali stabil saat meluncur cepat.",
	}),
	table.freeze({
		Id = "MagLevHoverPods",
		DisplayName = "Pod Hover Mag-Lev",
		Slot = "Tires",
		Rarity = "Legendary",
		BasePower = rarityPower.Legendary,
		Tags = table.freeze({ "Burst", "Gravity", "Light", "Shadow" }),
		VisualStyle = "MagLevHoverPods",
		PrimaryColor = Color3.fromRGB(24, 24, 36),
		AccentColor = Color3.fromRGB(245, 158, 11),
		Description = "Pod levitasi magnetik miring pengganti roda konvensional.",
	}),

	-- CORE (5 Rarities)
	table.freeze({
		Id = "StandardCell",
		DisplayName = "Sel Energi Standar",
		Slot = "Core",
		Rarity = "Common",
		BasePower = rarityPower.Common,
		Tags = table.freeze({ "Balanced" }),
		VisualStyle = "StandardCell",
		PrimaryColor = Color3.fromRGB(71, 85, 105),
		AccentColor = Color3.fromRGB(186, 230, 253),
		Description = "Sel energi sinkronisasi jam tangan kelas pemula.",
	}),
	table.freeze({
		Id = "ThermalCoil",
		DisplayName = "Kumparan Termal",
		Slot = "Core",
		Rarity = "Uncommon",
		BasePower = rarityPower.Uncommon,
		Tags = table.freeze({ "Burst", "Fire", "Toxic" }),
		VisualStyle = "ThermalCoil",
		PrimaryColor = Color3.fromRGB(68, 64, 60),
		AccentColor = Color3.fromRGB(56, 211, 108),
		Description = "Tabung kumparan panas bersirip pendingin pemercepat pengisian boost.",
	}),
	table.freeze({
		Id = "CryoCapacitor",
		DisplayName = "Kapasitor Krio-Drift",
		Slot = "Core",
		Rarity = "Rare",
		BasePower = rarityPower.Rare,
		Tags = table.freeze({ "Drift", "Ice", "Water", "Nature" }),
		VisualStyle = "CryoCapacitor",
		PrimaryColor = Color3.fromRGB(30, 58, 138),
		AccentColor = Color3.fromRGB(56, 189, 248),
		Description = "Inti kristal prismatik pendingin cepat penekan cooldown skill.",
	}),
	table.freeze({
		Id = "VoltOverdriveCore",
		DisplayName = "Inti Overdrive Petir",
		Slot = "Core",
		Rarity = "Epic",
		BasePower = rarityPower.Epic,
		Tags = table.freeze({ "Burst", "Lightning", "Metal", "Shadow" }),
		VisualStyle = "VoltOverdriveCore",
		PrimaryColor = Color3.fromRGB(39, 39, 54),
		AccentColor = Color3.fromRGB(168, 85, 247),
		Description = "Reaktor bola energi dengan dua pylon tegak penguat output elemental.",
	}),
	table.freeze({
		Id = "ChronoRiftReactor",
		DisplayName = "Reaktor Chrono-Rift",
		Slot = "Core",
		Rarity = "Legendary",
		BasePower = rarityPower.Legendary,
		Tags = table.freeze({ "Burst", "Chrono", "Void", "Gravity", "Light" }),
		VisualStyle = "ChronoRiftReactor",
		PrimaryColor = Color3.fromRGB(17, 24, 39),
		AccentColor = Color3.fromRGB(245, 158, 11),
		Description = "Bola singularitas melayang di dalam cincin giroskop sinkronisasi Power Coin.",
	}),
}

local byId: { [string]: Types.PartBlueprint } = {}
local orderedIds: { string } = {}
local bySlot: { [Types.PartSlot]: { Types.PartBlueprint } } = {
	Armor = {},
	Engine = {},
	Tires = {},
	Core = {},
}

for _, partDef in ipairs(orderedParts) do
	byId[partDef.Id] = partDef
	table.insert(orderedIds, partDef.Id)
	table.insert(bySlot[partDef.Slot], partDef)
end

PartCatalog.OrderedIds = table.freeze(orderedIds)
PartCatalog.ById = table.freeze(byId)
PartCatalog.BySlot = table.freeze({
	Armor = table.freeze(bySlot.Armor),
	Engine = table.freeze(bySlot.Engine),
	Tires = table.freeze(bySlot.Tires),
	Core = table.freeze(bySlot.Core),
})

function PartCatalog.Get(partId: string): Types.PartBlueprint?
	return byId[partId]
end

function PartCatalog.GetBySlot(slot: Types.PartSlot): { Types.PartBlueprint }
	return bySlot[slot]
end

function PartCatalog.GetAll(): { Types.PartBlueprint }
	return orderedParts
end

return table.freeze(PartCatalog)
