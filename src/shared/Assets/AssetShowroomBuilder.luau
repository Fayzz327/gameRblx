--!strict

local Workspace = game:GetService("Workspace")

local Shared = script.Parent.Parent
local CarCatalog = require(Shared:WaitForChild("Catalogs"):WaitForChild("CarCatalog"))
local Config = require(Shared:WaitForChild("Config"))
local PartCatalog = require(Shared:WaitForChild("Catalogs"):WaitForChild("PartCatalog"))
local Types = require(Shared:WaitForChild("Types"))
local Primitives = require(script.Parent:WaitForChild("BlockoutPrimitives"))
local CarBlockoutBuilder = require(script.Parent:WaitForChild("CarBlockoutBuilder"))
local PartBlockoutBuilder = require(script.Parent:WaitForChild("PartBlockoutBuilder"))

local SHOWROOM_NAME = "AssetShowroom"

local AssetShowroomBuilder = {}

local function createPedestal(
	parent: Instance,
	position: Vector3,
	size: Vector3,
	accentColor: Color3,
	name: string
): Part
	local base = Primitives.CreatePart({
		Name = name,
		Size = size,
		CFrame = CFrame.new(position + Vector3.new(0, size.Y * 0.5, 0)),
		Color = Color3.fromRGB(30, 41, 59),
		Material = Enum.Material.SmoothPlastic,
		CanCollide = true,
		Massless = false,
		Anchored = true,
		Parent = parent,
	})

	Primitives.CreatePart({
		Name = name .. "_Trim",
		Size = Vector3.new(size.X + 0.16, 0.14, size.Z + 0.16),
		CFrame = CFrame.new(position + Vector3.new(0, size.Y - 0.08, 0)),
		Color = accentColor,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Massless = true,
		Anchored = true,
		Parent = parent,
	})

	return base
end

local function createSectionHeader(parent: Instance, position: Vector3, title: string, subtitle: string, color: Color3)
	local signPost = Primitives.CreatePart({
		Name = "SectionSign_" .. title,
		Size = Vector3.new(12, 0.6, 0.6),
		CFrame = CFrame.new(position),
		Color = color,
		Material = Enum.Material.Neon,
		CanCollide = false,
		Massless = true,
		Anchored = true,
		Parent = parent,
	})
	Primitives.CreateLabel(signPost, title, subtitle, color, Vector3.new(0, 2.2, 0))
end

function AssetShowroomBuilder.ClearShowroom()
	local existing = Workspace:FindFirstChild(SHOWROOM_NAME)
	if existing then
		existing:Destroy()
	end
end

function AssetShowroomBuilder.BuildShowroom(origin: Vector3?): Folder
	AssetShowroomBuilder.ClearShowroom()

	local baseOrigin = origin or Config.Showroom.Origin

	local showroom = Instance.new("Folder")
	showroom.Name = SHOWROOM_NAME
	showroom.Parent = Workspace

	-- Clean showroom floor deck
	Primitives.CreatePart({
		Name = "ShowroomDeck",
		Size = Vector3.new(92, 1, 108),
		CFrame = CFrame.new(baseOrigin + Vector3.new(0, -0.5, -24)),
		Color = Color3.fromRGB(15, 23, 42),
		Material = Enum.Material.SmoothPlastic,
		CanCollide = true,
		Massless = false,
		Anchored = true,
		Parent = showroom,
	})

	-- Zone A: 14 Elemental Watch Cars (Row 1: 5 Standard, Row 2: 4 Standard, Row 3: 5 Special)
	local carsFolder = Instance.new("Folder")
	carsFolder.Name = "Cars_14Elements"
	carsFolder.Parent = showroom

	local standardCars: { Types.CarBlueprint } = {}
	local specialCars: { Types.CarBlueprint } = {}
	for _, carDef in ipairs(CarCatalog.GetAll()) do
		if carDef.Tier == "Special" then
			table.insert(specialCars, carDef)
		else
			table.insert(standardCars, carDef)
		end
	end

	createSectionHeader(
		carsFolder,
		baseOrigin + Vector3.new(0, 0.4, 23),
		"9 MOBIL ELEMEN DASAR",
		"Blockout Chasis + 4 Part Modular",
		Color3.fromRGB(56, 189, 248)
	)

	local carSpacingX = 14
	local carRowZ = { 13, -1 }
	for index, carDef in ipairs(standardCars) do
		local rowIndex = if index <= 5 then 1 else 2
		local colIndex = if rowIndex == 1 then index else (index - 5)
		local rowCount = if rowIndex == 1 then 5 else 4
		local xOffset = (colIndex - (rowCount + 1) * 0.5) * carSpacingX
		local padPos = baseOrigin + Vector3.new(xOffset, 0, carRowZ[rowIndex])

		local pedestal = createPedestal(carsFolder, padPos, Vector3.new(8.5, 0.8, 10.5), carDef.AccentColor, "Pedestal_" .. carDef.Id)
		local loadout = CarBlockoutBuilder.GetShowroomLoadout(carDef.Id)
		local carModel = CarBlockoutBuilder.AssembleCar(loadout, {
			Anchored = true,
			UseElementAccentOnParts = true,
		})
		if carModel then
			local liftY = 0.8 + (carDef.ChassisSize.Y * 0.5) + 0.95
			-- Face toward +Z (toward spawn/viewer)
			carModel:PivotTo(CFrame.new(padPos + Vector3.new(0, liftY, 0)) * CFrame.Angles(0, math.pi, 0))
			carModel.Parent = carsFolder
		end

		Primitives.CreateLabel(
			pedestal,
			carDef.DisplayName,
			string.format("%s | %s", string.upper(carDef.Element), carDef.DodgeName),
			carDef.AccentColor,
			Vector3.new(0, 4.4, 0)
		)
	end

	createSectionHeader(
		carsFolder,
		baseOrigin + Vector3.new(0, 0.4, -10),
		"5 MOBIL ELEMEN KHUSUS",
		"Shadow • Light • Gravity • Chrono • Void",
		Color3.fromRGB(192, 132, 252)
	)

	for index, carDef in ipairs(specialCars) do
		local xOffset = (index - 3) * carSpacingX
		local padPos = baseOrigin + Vector3.new(xOffset, 0, -20)

		local pedestal = createPedestal(carsFolder, padPos, Vector3.new(8.5, 1.0, 10.5), carDef.AccentColor, "Pedestal_" .. carDef.Id)
		local loadout = CarBlockoutBuilder.GetShowroomLoadout(carDef.Id)
		local carModel = CarBlockoutBuilder.AssembleCar(loadout, {
			Anchored = true,
			UseElementAccentOnParts = true,
		})
		if carModel then
			local liftY = 1.0 + (carDef.ChassisSize.Y * 0.5) + 0.95
			carModel:PivotTo(CFrame.new(padPos + Vector3.new(0, liftY, 0)) * CFrame.Angles(0, math.pi, 0))
			carModel.Parent = carsFolder
		end

		Primitives.CreateLabel(
			pedestal,
			"[KHUSUS] " .. carDef.DisplayName,
			string.format("%s | %s", string.upper(carDef.Element), carDef.DodgeName),
			carDef.AccentColor,
			Vector3.new(0, 4.6, 0)
		)
	end

	-- Zone B: 20 Modular Parts (4 Slots x 5 Rarities)
	local partsFolder = Instance.new("Folder")
	partsFolder.Name = "Parts_20Modular"
	partsFolder.Parent = showroom

	createSectionHeader(
		partsFolder,
		baseOrigin + Vector3.new(0, 0.4, -31),
		"20 PART MODULAR (4 SLOT × 5 RARITY)",
		"Common -> Uncommon -> Rare -> Epic -> Legendary",
		Color3.fromRGB(245, 158, 11)
	)

	local slotOrder: { Types.PartSlot } = { "Armor", "Engine", "Tires", "Core" }
	local partSpacingX = 12
	local partSpacingZ = 10.5
	local startPartZ = -39

	for rowIndex, slotName in ipairs(slotOrder) do
		local slotParts = PartCatalog.GetBySlot(slotName)
		local zPos = startPartZ - (rowIndex - 1) * partSpacingZ

		for colIndex, partDef in ipairs(slotParts) do
			local xOffset = (colIndex - 3) * partSpacingX
			local padPos = baseOrigin + Vector3.new(xOffset, 0, zPos)
			local rarityColors = Config.RarityColors :: { [string]: Color3 }
			local rarityColor = rarityColors[partDef.Rarity] or partDef.AccentColor

			local pedestal = createPedestal(partsFolder, padPos, Vector3.new(6.2, 1.4, 6.2), rarityColor, "Pedestal_" .. partDef.Id)
			local partModel = PartBlockoutBuilder.BuildPart(partDef.Id)
			if partModel then
				local mountY = if slotName == "Tires" then 1.55 else 2.25
				partModel:PivotTo(CFrame.new(padPos + Vector3.new(0, mountY, 0)) * CFrame.Angles(0, math.pi, 0))
				Primitives.SetAnchored(partModel, true)
				partModel.Parent = partsFolder
			end

			Primitives.CreateLabel(
				pedestal,
				partDef.DisplayName,
				string.format("%s • %s (PWR %d)", slotName, partDef.Rarity, partDef.BasePower),
				rarityColor,
				Vector3.new(0, 3.6, 0)
			)
		end
	end

	return showroom
end

return AssetShowroomBuilder
