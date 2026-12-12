--!strict

local Types = require(script.Parent.Parent:WaitForChild("Types"))

local CarCatalog = {}

local orderedBlueprints: { Types.CarBlueprint } = {
	-- 9 Standard Elemental Watch Cars
	table.freeze({
		Id = "IceCar",
		DisplayName = "Frostbite V1",
		Element = "Ice",
		Tier = "Standard",
		BodyStyle = "AeroWedge",
		DodgeName = "Ice Slide",
		PrimaryColor = Color3.fromRGB(186, 230, 253),
		SecondaryColor = Color3.fromRGB(30, 58, 138),
		AccentColor = Color3.fromRGB(56, 189, 248),
		ChassisSize = Vector3.new(3.6, 1.15, 6.8),
		Description = "Chasis aerodinamis ramping dengan sirip krio untuk drift es licin.",
	}),
	table.freeze({
		Id = "FireCar",
		DisplayName = "Ignis Striker",
		Element = "Fire",
		Tier = "Standard",
		BodyStyle = "MuscleCoupe",
		DodgeName = "Oil Spill & Ignite",
		PrimaryColor = Color3.fromRGB(220, 38, 38),
		SecondaryColor = Color3.fromRGB(41, 37, 36),
		AccentColor = Color3.fromRGB(249, 115, 22),
		ChassisSize = Vector3.new(3.9, 1.25, 6.9),
		Description = "Coupe agresif dengan ventilasi api samping dan intake depan lebar.",
	}),
	table.freeze({
		Id = "WindCar",
		DisplayName = "Zephyr Wing",
		Element = "Wind",
		Tier = "Standard",
		BodyStyle = "GliderWing",
		DodgeName = "Aero Glide",
		PrimaryColor = Color3.fromRGB(209, 250, 229),
		SecondaryColor = Color3.fromRGB(15, 118, 110),
		AccentColor = Color3.fromRGB(52, 211, 153),
		ChassisSize = Vector3.new(3.5, 1.05, 7.1),
		Description = "Bodi ringan bergaya glider dengan sayap samping untuk melayang singkat.",
	}),
	table.freeze({
		Id = "EarthCar",
		DisplayName = "Terraclaw",
		Element = "Earth",
		Tier = "Standard",
		BodyStyle = "HeavyBrawler",
		DodgeName = "Submerge",
		PrimaryColor = Color3.fromRGB(161, 98, 7),
		SecondaryColor = Color3.fromRGB(68, 64, 60),
		AccentColor = Color3.fromRGB(234, 179, 8),
		ChassisSize = Vector3.new(4.2, 1.45, 6.7),
		Description = "Brawler berat berpelindung tebal yang mampu menyelam dan meledak dari tanah.",
	}),
	table.freeze({
		Id = "LightningCar",
		DisplayName = "Voltspike",
		Element = "Lightning",
		Tier = "Standard",
		BodyStyle = "StealthBolt",
		DodgeName = "Volt Surge",
		PrimaryColor = Color3.fromRGB(30, 41, 59),
		SecondaryColor = Color3.fromRGB(37, 99, 235),
		AccentColor = Color3.fromRGB(250, 204, 21),
		ChassisSize = Vector3.new(3.6, 1.1, 7.0),
		Description = "Interceptor tajam bersirip petir untuk dash zig-zag berkecepatan tinggi.",
	}),
	table.freeze({
		Id = "WaterCar",
		DisplayName = "Hydrojet",
		Element = "Water",
		Tier = "Standard",
		BodyStyle = "HydroHull",
		DodgeName = "Hydro Surge",
		PrimaryColor = Color3.fromRGB(14, 116, 144),
		SecondaryColor = Color3.fromRGB(224, 242, 254),
		AccentColor = Color3.fromRGB(34, 211, 238),
		ChassisSize = Vector3.new(3.8, 1.2, 7.0),
		Description = "Lambung kembar bergaya hydrofoil dengan pendorong gelombang air.",
	}),
	table.freeze({
		Id = "MetalCar",
		DisplayName = "Ironclad X",
		Element = "Metal",
		Tier = "Standard",
		BodyStyle = "IronRammer",
		DodgeName = "Iron Guard",
		PrimaryColor = Color3.fromRGB(148, 163, 184),
		SecondaryColor = Color3.fromRGB(51, 65, 85),
		AccentColor = Color3.fromRGB(226, 232, 240),
		ChassisSize = Vector3.new(4.3, 1.4, 6.9),
		Description = "Rangka baja industrial dengan roll-cage eksternal tahan knockback.",
	}),
	table.freeze({
		Id = "ToxicCar",
		DisplayName = "Venomfang",
		Element = "Toxic",
		Tier = "Standard",
		BodyStyle = "HazardBuggy",
		DodgeName = "Venom Trail",
		PrimaryColor = Color3.fromRGB(39, 39, 42),
		SecondaryColor = Color3.fromRGB(77, 124, 15),
		AccentColor = Color3.fromRGB(163, 230, 53),
		ChassisSize = Vector3.new(3.8, 1.2, 6.6),
		Description = "Buggy rendah bertabung kimia ganda penyebar kabut asam korosif.",
	}),
	table.freeze({
		Id = "NatureCar",
		DisplayName = "Thornrunner",
		Element = "Nature",
		Tier = "Standard",
		BodyStyle = "OrganicThorn",
		DodgeName = "Thorn Dash",
		PrimaryColor = Color3.fromRGB(22, 101, 52),
		SecondaryColor = Color3.fromRGB(101, 67, 33),
		AccentColor = Color3.fromRGB(74, 222, 128),
		ChassisSize = Vector3.new(3.7, 1.2, 6.8),
		Description = "Chasis organik bertulang sulur dengan spoiler bilah daun regeneratif.",
	}),

	-- 5 Special Elemental Watch Cars
	table.freeze({
		Id = "ShadowCar",
		DisplayName = "Eclipse Phantom",
		Element = "Shadow",
		Tier = "Special",
		BodyStyle = "PhantomBlade",
		DodgeName = "Phase Cloak",
		PrimaryColor = Color3.fromRGB(24, 24, 27),
		SecondaryColor = Color3.fromRGB(59, 7, 100),
		AccentColor = Color3.fromRGB(168, 85, 247),
		ChassisSize = Vector3.new(3.6, 1.05, 7.2),
		Description = "Chasis stealth tipis dengan ekor bilah ganda yang dapat menghilang singkat.",
	}),
	table.freeze({
		Id = "LightCar",
		DisplayName = "Solstice Prism",
		Element = "Light",
		Tier = "Special",
		BodyStyle = "PrismHyper",
		DodgeName = "Prism Dash",
		PrimaryColor = Color3.fromRGB(248, 250, 252),
		SecondaryColor = Color3.fromRGB(217, 119, 6),
		AccentColor = Color3.fromRGB(253, 224, 71),
		ChassisSize = Vector3.new(3.7, 1.08, 7.2),
		Description = "Hypercar prisma putih-emas untuk dash secepat cahaya dan efek silau.",
	}),
	table.freeze({
		Id = "GravityCar",
		DisplayName = "Graviton Orbit",
		Element = "Gravity",
		Tier = "Special",
		BodyStyle = "OrbitRing",
		DodgeName = "Gravity Well",
		PrimaryColor = Color3.fromRGB(49, 46, 129),
		SecondaryColor = Color3.fromRGB(30, 27, 75),
		AccentColor = Color3.fromRGB(232, 121, 249),
		ChassisSize = Vector3.new(3.9, 1.25, 6.9),
		Description = "Rangka futuristik bercincin gravitasi melayang pengendali medan tarik.",
	}),
	table.freeze({
		Id = "ChronoCar",
		DisplayName = "Chronos Dial",
		Element = "Chrono",
		Tier = "Special",
		BodyStyle = "ChronoRoadster",
		DodgeName = "Time Rewind",
		PrimaryColor = Color3.fromRGB(15, 23, 42),
		SecondaryColor = Color3.fromRGB(180, 130, 52),
		AccentColor = Color3.fromRGB(56, 232, 255),
		ChassisSize = Vector3.new(3.7, 1.15, 7.0),
		Description = "Roadster bertema jam tangan dengan cincin kronometer pemutar balik waktu.",
	}),
	table.freeze({
		Id = "VoidCar",
		DisplayName = "Riftwalker",
		Element = "Void",
		Tier = "Special",
		BodyStyle = "RiftSplit",
		DodgeName = "Warp Teleport",
		PrimaryColor = Color3.fromRGB(17, 12, 34),
		SecondaryColor = Color3.fromRGB(88, 28, 135),
		AccentColor = Color3.fromRGB(192, 132, 252),
		ChassisSize = Vector3.new(3.9, 1.18, 7.1),
		Description = "Interceptor bodi terbelah dengan celah dimensi untuk teleport & twin portal.",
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

return table.freeze(CarCatalog)
