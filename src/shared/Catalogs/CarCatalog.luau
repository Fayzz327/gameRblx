--!strict

local Types = require(script.Parent.Parent:WaitForChild("Types"))

local CarCatalog = {}

local orderedBlueprints: { Types.CarBlueprint } = {
	-- =========================================================================
	-- Class 1: Starter Elements (4 — Pilih 1 gratis di slot awal)
	-- =========================================================================
	table.freeze({
		Id = "FireCar",
		DisplayName = "Phoenix Aero",
		Element = "Fire",
		ElementClass = "Starter",
		Tier = "Standard",
		BodyStyle = "MuscleCoupe",
		DodgeName = "Oil Spill & Ignite",
		PrimaryColor = Color3.fromRGB(194, 26, 20),
		SecondaryColor = Color3.fromRGB(219, 158, 46),
		AccentColor = Color3.fromRGB(255, 133, 26),
		ChassisSize = Vector3.new(3.8, 1.18, 7.0),
		Description = "Stage-1 Fire C: coupe crimson-emas ramping dengan chevron kap dan ujung spoiler api.",
		ModelAssetFile = "assets/3d/cars/01_fire_phoenix_aero.glb",
	}),
	table.freeze({
		Id = "WaterCar",
		DisplayName = "Abyssal Manta",
		Element = "Water",
		ElementClass = "Starter",
		Tier = "Standard",
		BodyStyle = "HydroHull",
		DodgeName = "Hydro Surge",
		PrimaryColor = Color3.fromRGB(18, 56, 122),
		SecondaryColor = Color3.fromRGB(20, 107, 163),
		AccentColor = Color3.fromRGB(36, 230, 255),
		ChassisSize = Vector3.new(3.8, 1.15, 7.0),
		Description = "Stage-1 Water D: siluet manta laut dalam dengan lengkungan sirip bioluminesens cyan (Evolve -> Ice).",
		ModelAssetFile = "assets/3d/cars/02_water_abyssal_manta.glb",
	}),
	table.freeze({
		Id = "WindCar",
		DisplayName = "Zephyr Falcon",
		Element = "Wind",
		ElementClass = "Starter",
		Tier = "Standard",
		BodyStyle = "GliderWing",
		DodgeName = "Aero Glide",
		PrimaryColor = Color3.fromRGB(224, 235, 237),
		SecondaryColor = Color3.fromRGB(26, 148, 122),
		AccentColor = Color3.fromRGB(46, 245, 184),
		ChassisSize = Vector3.new(3.6, 1.08, 7.1),
		Description = "Stage-1 Wind A: coupe aerodinamis putih-emerald dengan scoop atap dan sayap glider ringan.",
		ModelAssetFile = "assets/3d/cars/03_wind_zephyr_falcon.glb",
	}),
	table.freeze({
		Id = "RockCar",
		DisplayName = "Crystal Geode",
		Element = "Rock",
		ElementClass = "Starter",
		Tier = "Standard",
		BodyStyle = "HeavyBrawler",
		DodgeName = "Submerge",
		PrimaryColor = Color3.fromRGB(51, 56, 66),
		SecondaryColor = Color3.fromRGB(143, 102, 51),
		AccentColor = Color3.fromRGB(255, 173, 31),
		ChassisSize = Vector3.new(4.0, 1.28, 6.9),
		Description = "Stage-1 Rock (Earth E): bodi faceted obsidian-perunggu dengan kristal amber ringkas di buritan.",
		ModelAssetFile = "assets/3d/cars/04_earth_crystal_geode.glb",
	}),

	-- =========================================================================
	-- Class 2: Advanced Elements (4 — Gacha / Progression)
	-- =========================================================================
	table.freeze({
		Id = "LightningCar",
		DisplayName = "Voltspike",
		Element = "Lightning",
		ElementClass = "Advanced",
		Tier = "Standard",
		BodyStyle = "StealthBolt",
		DodgeName = "Volt Surge",
		PrimaryColor = Color3.fromRGB(26, 46, 117),
		SecondaryColor = Color3.fromRGB(46, 77, 158),
		AccentColor = Color3.fromRGB(255, 224, 31),
		ChassisSize = Vector3.new(3.7, 1.12, 7.0),
		Description = "Stage-1 Lightning A: interceptor cobalt-kuning dengan lambang petir kap & sirip volt belakang.",
		ModelAssetFile = "assets/3d/cars/05_lightning_voltspike.glb",
	}),
	table.freeze({
		Id = "MetalCar",
		DisplayName = "Chrome Valkyrie",
		Element = "Metal",
		ElementClass = "Advanced",
		Tier = "Standard",
		BodyStyle = "IronRammer",
		DodgeName = "Iron Guard",
		PrimaryColor = Color3.fromRGB(209, 217, 227),
		SecondaryColor = Color3.fromRGB(143, 153, 168),
		AccentColor = Color3.fromRGB(189, 230, 255),
		ChassisSize = Vector3.new(3.9, 1.20, 7.0),
		Description = "Stage-1 Metal B: hypercar liquid-chrome dengan sirip dorsal Valkyrie & sayap ganda chrome.",
		ModelAssetFile = "assets/3d/cars/06_metal_chrome_valkyrie.glb",
	}),
	table.freeze({
		Id = "LeafCar",
		DisplayName = "Thornrunner",
		Element = "Leaf",
		ElementClass = "Advanced",
		Tier = "Standard",
		BodyStyle = "OrganicThorn",
		DodgeName = "Thorn Dash",
		PrimaryColor = Color3.fromRGB(31, 112, 43),
		SecondaryColor = Color3.fromRGB(143, 97, 46),
		AccentColor = Color3.fromRGB(61, 255, 138),
		ChassisSize = Vector3.new(3.7, 1.16, 6.9),
		Description = "Stage-1 Leaf (Nature A): chasis zamrud-perunggu dengan pelat hidung perunggu & core samping menyala.",
		ModelAssetFile = "assets/3d/cars/07_nature_thornrunner.glb",
	}),
	table.freeze({
		Id = "ToxicCar",
		DisplayName = "Viper Striker",
		Element = "Toxic",
		ElementClass = "Advanced",
		Tier = "Standard",
		BodyStyle = "HazardBuggy",
		DodgeName = "Venom Trail",
		PrimaryColor = Color3.fromRGB(20, 61, 28),
		SecondaryColor = Color3.fromRGB(26, 31, 33),
		AccentColor = Color3.fromRGB(143, 255, 36),
		ChassisSize = Vector3.new(3.8, 1.16, 6.9),
		Description = "Stage-1 Toxic B: coupe hijau racun-karbon dengan taring viper neon lime & insang samping menyala.",
		ModelAssetFile = "assets/3d/cars/08_toxic_viper_striker.glb",
	}),

	-- =========================================================================
	-- Evolve Form (Ditunda untuk fase Evolve — tetap terdaftar agar kompatibel)
	-- =========================================================================
	table.freeze({
		Id = "IceCar",
		DisplayName = "Frostbite V1",
		Element = "Ice",
		ElementClass = "Evolve",
		Tier = "Standard",
		BodyStyle = "AeroWedge",
		DodgeName = "Ice Slide",
		PrimaryColor = Color3.fromRGB(186, 230, 253),
		SecondaryColor = Color3.fromRGB(30, 58, 138),
		AccentColor = Color3.fromRGB(56, 189, 248),
		ChassisSize = Vector3.new(3.7, 1.14, 7.0),
		Description = "Bentuk evolusi krio dari elemen Water (dikerjakan di tahap Evolve berikutnya).",
		EvolvesFrom = "Water",
	}),

	-- =========================================================================
	-- Class 3: Eclipse Elements (2 — Special Rare Tier)
	-- =========================================================================
	table.freeze({
		Id = "ShadowCar",
		DisplayName = "Spectral Wraith",
		Element = "Shadow",
		ElementClass = "Eclipse",
		Tier = "Special",
		BodyStyle = "PhantomBlade",
		DodgeName = "Phase Cloak",
		PrimaryColor = Color3.fromRGB(19, 21, 24),
		SecondaryColor = Color3.fromRGB(51, 56, 66),
		AccentColor = Color3.fromRGB(204, 235, 245),
		ChassisSize = Vector3.new(3.7, 1.10, 7.1),
		Description = "Stage-1 Shadow F: siluet obsidian gelap dengan aksen abu-perak menyala & sayap stealth.",
		ModelAssetFile = "assets/3d/cars/09_shadow_spectral_wraith.glb",
	}),
	table.freeze({
		Id = "LightCar",
		DisplayName = "Photon Drifter",
		Element = "Light",
		ElementClass = "Eclipse",
		Tier = "Special",
		BodyStyle = "PrismHyper",
		DodgeName = "Prism Dash",
		PrimaryColor = Color3.fromRGB(235, 237, 242),
		SecondaryColor = Color3.fromRGB(209, 166, 66),
		AccentColor = Color3.fromRGB(255, 224, 112),
		ChassisSize = Vector3.new(3.7, 1.10, 7.1),
		Description = "Stage-1 Light F: hypercar putih mutiara-emas bersih dengan garis atap emas & bilah prisma cahaya.",
		ModelAssetFile = "assets/3d/cars/10_light_photon_drifter.glb",
	}),

	-- =========================================================================
	-- Class 4: Cosmic Elements (3 — Mythic / Apex Tier)
	-- =========================================================================
	table.freeze({
		Id = "GravityCar",
		DisplayName = "Nebula Vortex",
		Element = "Gravity",
		ElementClass = "Cosmic",
		Tier = "Special",
		BodyStyle = "OrbitRing",
		DodgeName = "Gravity Well",
		PrimaryColor = Color3.fromRGB(46, 33, 122),
		SecondaryColor = Color3.fromRGB(173, 56, 189),
		AccentColor = Color3.fromRGB(235, 82, 255),
		ChassisSize = Vector3.new(3.8, 1.16, 7.1),
		Description = "Stage-1 Gravity F: chasis indigo kosmik bercincin pusaran gravitasi neon & roda cincin ganda.",
		ModelAssetFile = "assets/3d/cars/11_gravity_nebula_vortex.glb",
	}),
	table.freeze({
		Id = "ChronoCar",
		DisplayName = "Hourglass Hyper",
		Element = "Chrono",
		ElementClass = "Cosmic",
		Tier = "Special",
		BodyStyle = "ChronoRoadster",
		DodgeName = "Time Rewind",
		PrimaryColor = Color3.fromRGB(189, 145, 79),
		SecondaryColor = Color3.fromRGB(20, 87, 107),
		AccentColor = Color3.fromRGB(41, 245, 255),
		ChassisSize = Vector3.new(3.7, 1.18, 7.1),
		Description = "Stage-1 Chrono B: hypercar perunggu-emas dengan kubah kaca transparan & jam pasir cyan 3D di kokpit.",
		ModelAssetFile = "assets/3d/cars/12_chrono_hourglass_hyper.glb",
	}),
	table.freeze({
		Id = "VoidCar",
		DisplayName = "Tesseract Warp",
		Element = "Void",
		ElementClass = "Cosmic",
		Tier = "Special",
		BodyStyle = "RiftSplit",
		DodgeName = "Warp Teleport",
		PrimaryColor = Color3.fromRGB(23, 51, 66),
		SecondaryColor = Color3.fromRGB(199, 158, 71),
		AccentColor = Color3.fromRGB(61, 240, 255),
		ChassisSize = Vector3.new(3.8, 1.15, 7.1),
		Description = "Stage-1 Void E: chasis faceted teal gelap dengan aksen emas geometris & garis dimensi cyan.",
		ModelAssetFile = "assets/3d/cars/13_void_tesseract_warp.glb",
	}),
}

local byId: { [string]: Types.CarBlueprint } = {}
local orderedIds: { string } = {}

for _, blueprint in ipairs(orderedBlueprints) do
	byId[blueprint.Id] = blueprint
	table.insert(orderedIds, blueprint.Id)
end

CarCatalog.OrderedIds = table.freeze(orderedIds)
CarCatalog.ById = table.freeze(byId)

function CarCatalog.Get(carId: string): Types.CarBlueprint?
	return byId[carId]
end

function CarCatalog.GetAll(): { Types.CarBlueprint }
	return orderedBlueprints
end

function CarCatalog.GetByClass(elementClass: Types.ElementClass): { Types.CarBlueprint }
	local results: { Types.CarBlueprint } = {}
	for _, blueprint in ipairs(orderedBlueprints) do
		if blueprint.ElementClass == elementClass then
			table.insert(results, blueprint)
		end
	end
	return results
end

return table.freeze(CarCatalog)
