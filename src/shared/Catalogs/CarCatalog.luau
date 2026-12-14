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
		Id = "EarthCar",
		DisplayName = "Crystal Geode",
		Element = "Earth",
		ElementClass = "Starter",
		Tier = "Standard",
		BodyStyle = "HeavyBrawler",
		DodgeName = "Submerge",
		PrimaryColor = Color3.fromRGB(51, 56, 66),
		SecondaryColor = Color3.fromRGB(143, 102, 51),
		AccentColor = Color3.fromRGB(255, 173, 31),
		ChassisSize = Vector3.new(4.0, 1.28, 6.9),
		Description = "Stage-1 Earth E: bodi faceted obsidian-perunggu dengan kristal amber ringkas di buritan.",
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
		Id = "NatureCar",
		DisplayName = "Thornrunner",
		Element = "Nature",
		ElementClass = "Advanced",
		Tier = "Standard",
		BodyStyle = "OrganicThorn",
		DodgeName = "Thorn Dash",
		PrimaryColor = Color3.fromRGB(31, 117, 51),
		SecondaryColor = Color3.fromRGB(143, 102, 51),
		AccentColor = Color3.fromRGB(61, 250, 128),
		ChassisSize = Vector3.new(3.7, 1.16, 6.9),
		Description = "Stage-1 Nature A: chasis zamrud-perunggu dengan crest daun hidung dan core samping menyala.",
		ModelAssetFile = "assets/3d/cars/06_nature_thornrunner.glb",
	}),
	table.freeze({
		Id = "ToxicCar",
		DisplayName = "Viper Striker",
		Element = "Toxic",
		ElementClass = "Advanced",
		Tier = "Standard",
		BodyStyle = "HazardBuggy",
		DodgeName = "Venom Trail",
		PrimaryColor = Color3.fromRGB(26, 71, 36),
		SecondaryColor = Color3.fromRGB(28, 33, 36),
		AccentColor = Color3.fromRGB(133, 255, 31),
		ChassisSize = Vector3.new(3.8, 1.16, 6.9),
		Description = "Stage-1 Toxic B: coupe hijau racun-karbon dengan taring viper neon lime di grille depan.",
		ModelAssetFile = "assets/3d/cars/07_toxic_viper_striker.glb",
	}),
	table.freeze({
		Id = "MetalCar",
		DisplayName = "Ironclad X",
		Element = "Metal",
		ElementClass = "Advanced",
		Tier = "Standard",
		BodyStyle = "IronRammer",
		DodgeName = "Iron Guard",
		PrimaryColor = Color3.fromRGB(148, 163, 184),
		SecondaryColor = Color3.fromRGB(51, 65, 85),
		AccentColor = Color3.fromRGB(226, 232, 240),
		ChassisSize = Vector3.new(4.2, 1.35, 6.9),
		Description = "Rangka baja industrial tahan knockback (menunggu pilihan varian final Metal dari user).",
	}),

	-- =========================================================================
	-- Evolve Form: Water -> Ice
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
		Description = "Bentuk evolusi krio dari elemen Water untuk drift es licin & efek beku area.",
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
		PrimaryColor = Color3.fromRGB(19, 20, 24),
		SecondaryColor = Color3.fromRGB(61, 66, 77),
		AccentColor = Color3.fromRGB(209, 224, 235),
		ChassisSize = Vector3.new(3.7, 1.08, 7.2),
		Description = "Stage-1 Shadow F: siluet matte hitam pekat dengan aksen garis abu menyala & sayap stealth.",
		ModelAssetFile = "assets/3d/cars/08_shadow_spectral_wraith.glb",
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
		SecondaryColor = Color3.fromRGB(209, 168, 71),
		AccentColor = Color3.fromRGB(255, 224, 112),
		ChassisSize = Vector3.new(3.7, 1.10, 7.2),
		Description = "Stage-1 Light F: hypercar putih mutiara-emas bersih dengan bilah prisma cahaya di kap.",
		ModelAssetFile = "assets/3d/cars/09_light_photon_drifter.glb",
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
		PrimaryColor = Color3.fromRGB(51, 36, 128),
		SecondaryColor = Color3.fromRGB(158, 46, 163),
		AccentColor = Color3.fromRGB(230, 87, 255),
		ChassisSize = Vector3.new(3.8, 1.16, 7.1),
		Description = "Stage-1 Gravity F: chasis indigo kosmik bercincin pusaran gravitasi neon magenta di samping.",
		ModelAssetFile = "assets/3d/cars/10_gravity_nebula_vortex.glb",
	}),
	table.freeze({
		Id = "ChronoCar",
		DisplayName = "Hourglass Hyper",
		Element = "Chrono",
		ElementClass = "Cosmic",
		Tier = "Special",
		BodyStyle = "ChronoRoadster",
		DodgeName = "Time Rewind",
		PrimaryColor = Color3.fromRGB(189, 148, 82),
		SecondaryColor = Color3.fromRGB(26, 92, 112),
		AccentColor = Color3.fromRGB(41, 240, 250),
		ChassisSize = Vector3.new(3.7, 1.18, 7.1),
		Description = "Stage-1 Chrono B: hypercar perunggu-emas dengan kubah kokpit cyan menyala & emblem jam pasir.",
		ModelAssetFile = "assets/3d/cars/11_chrono_hourglass_hyper.glb",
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
		AccentColor = Color3.fromRGB(61, 240, 250),
		ChassisSize = Vector3.new(3.8, 1.15, 7.1),
		Description = "Stage-1 Void E: chasis faceted teal gelap dengan garis dimensi cyan & jahitan emas bersih.",
		ModelAssetFile = "assets/3d/cars/12_void_tesseract_warp.glb",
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
