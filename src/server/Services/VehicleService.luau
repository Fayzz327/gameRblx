--!strict

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")
local Workspace = game:GetService("Workspace")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Assets = Shared:WaitForChild("Assets")
local Catalogs = Shared:WaitForChild("Catalogs")

local CarBlockoutBuilder = require(Assets:WaitForChild("CarBlockoutBuilder"))
local CarCatalog = require(Catalogs:WaitForChild("CarCatalog"))
local Config = require(Shared:WaitForChild("Config"))
local PartCatalog = require(Catalogs:WaitForChild("PartCatalog"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Types = require(Shared:WaitForChild("Types"))

local BOOST_DURATION_SECONDS = 1.5
local BOOST_REGEN_SYNC_INTERVAL = 0.5
local CARS_FOLDER_NAME = "WatchCars"

local VehicleService = {}

local statesByUserId: { [number]: Types.CarRuntimeState } = {}
local modelsByUserId: { [number]: Model } = {}
local boostExpiresAtByUserId: { [number]: number } = {}
local lastBoostSyncAtByUserId: { [number]: number } = {}
local carStateEvent: RemoteEvent? = nil
local carsFolder: Folder? = nil

local function ensureCarsFolder(): Folder
	if carsFolder and carsFolder.Parent then
		return carsFolder
	end

	local existing = Workspace:FindFirstChild(CARS_FOLDER_NAME)
	if existing and existing:IsA("Folder") then
		carsFolder = existing
		return existing
	end

	local folder = Instance.new("Folder")
	folder.Name = CARS_FOLDER_NAME
	folder.Parent = Workspace
	carsFolder = folder
	return folder
end

local function cloneDefaultLoadout(): Types.CarModLoadout
	return {
		CarId = Config.DefaultLoadout.CarId,
		Armor = Config.DefaultLoadout.Armor,
		Engine = Config.DefaultLoadout.Engine,
		Tires = Config.DefaultLoadout.Tires,
		Core = Config.DefaultLoadout.Core,
	}
end

local function createFullPartIntegrity(): Types.CarPartIntegrity
	return {
		Armor = 100,
		Engine = 100,
		Core = 100,
		Tires = 100,
	}
end

local function resolveElement(carId: string): Types.ElementId
	local blueprint = CarCatalog.Get(carId)
	if blueprint then
		return blueprint.Element
	end
	return "Fire"
end

local function cloneState(state: Types.CarRuntimeState): Types.CarRuntimeState
	return {
		OwnerUserId = state.OwnerUserId,
		IsSummoned = state.IsSummoned,
		Element = state.Element,
		Health = state.Health,
		MaxHealth = state.MaxHealth,
		BoostEnergy = state.BoostEnergy,
		MaxBoostEnergy = state.MaxBoostEnergy,
		IsBoosting = state.IsBoosting,
		ShieldActive = state.ShieldActive,
		ShieldExpiresAt = state.ShieldExpiresAt,
		Parts = {
			Armor = state.Parts.Armor,
			Engine = state.Parts.Engine,
			Core = state.Parts.Core,
			Tires = state.Parts.Tires,
		},
		Loadout = {
			CarId = state.Loadout.CarId,
			Armor = state.Loadout.Armor,
			Engine = state.Loadout.Engine,
			Tires = state.Loadout.Tires,
			Core = state.Loadout.Core,
		},
	}
end

local function syncPlayerState(player: Player, state: Types.CarRuntimeState)
	if not carStateEvent then
		return
	end
	carStateEvent:FireClient(player, cloneState(state))
end

local function syncByUserId(userId: number, state: Types.CarRuntimeState)
	local player = Players:GetPlayerByUserId(userId)
	if player then
		syncPlayerState(player, state)
	end
end

local function destroyCarModel(userId: number)
	local existingModel = modelsByUserId[userId]
	if existingModel then
		existingModel:Destroy()
		modelsByUserId[userId] = nil
	end
end

local function computeSpawnCFrame(player: Player): CFrame
	local character = player.Character
	if character then
		local rootPart = character:FindFirstChild("HumanoidRootPart")
		if rootPart and rootPart:IsA("BasePart") then
			local look = rootPart.CFrame.LookVector
			local flatLook = Vector3.new(look.X, 0, look.Z)
			if flatLook.Magnitude < 0.01 then
				flatLook = Vector3.new(0, 0, -1)
			else
				flatLook = flatLook.Unit
			end

			local spawnPos = rootPart.Position + flatLook * Config.Vehicle.SpawnDistanceFromMaster + Vector3.new(0, 2.2, 0)
			return CFrame.lookAt(spawnPos, spawnPos + flatLook)
		end
	end

	return CFrame.new(0, 4, 0)
end

local function spawnCarModel(player: Player, state: Types.CarRuntimeState, pivotOverride: CFrame?)
	local userId = player.UserId
	destroyCarModel(userId)

	local assembled = CarBlockoutBuilder.AssembleCar(state.Loadout, {
		Anchored = false,
		UseElementAccentOnParts = true,
		OwnerUserId = userId,
	})
	if not assembled then
		return
	end

	assembled.Name = string.format("%s_%d", state.Loadout.CarId, userId)
	assembled:PivotTo(pivotOverride or computeSpawnCFrame(player))
	assembled.Parent = ensureCarsFolder()

	if assembled.PrimaryPart then
		assembled.PrimaryPart:SetNetworkOwner(player)
	end

	modelsByUserId[userId] = assembled
end

function VehicleService.Init()
	carStateEvent = Remotes.GetEvent(Remotes.RemoteNames.CarStateUpdate)
	ensureCarsFolder()
end

function VehicleService.RegisterPlayer(player: Player)
	local userId = player.UserId
	local loadout = cloneDefaultLoadout()
	local state: Types.CarRuntimeState = {
		OwnerUserId = userId,
		IsSummoned = false,
		Element = resolveElement(loadout.CarId),
		Health = Config.Vehicle.BaseMaxHealth,
		MaxHealth = Config.Vehicle.BaseMaxHealth,
		BoostEnergy = Config.Vehicle.MaxBoostEnergy,
		MaxBoostEnergy = Config.Vehicle.MaxBoostEnergy,
		IsBoosting = false,
		ShieldActive = false,
		ShieldExpiresAt = 0,
		Parts = createFullPartIntegrity(),
		Loadout = loadout,
	}

	statesByUserId[userId] = state
	boostExpiresAtByUserId[userId] = nil
	lastBoostSyncAtByUserId[userId] = nil
	syncPlayerState(player, state)
end

function VehicleService.UnregisterPlayer(player: Player)
	local userId = player.UserId
	destroyCarModel(userId)
	statesByUserId[userId] = nil
	boostExpiresAtByUserId[userId] = nil
	lastBoostSyncAtByUserId[userId] = nil
end

function VehicleService.GetState(player: Player): Types.CarRuntimeState?
	return statesByUserId[player.UserId]
end

function VehicleService.GetStateByUserId(userId: number): Types.CarRuntimeState?
	return statesByUserId[userId]
end

function VehicleService.GetModel(player: Player): Model?
	return modelsByUserId[player.UserId]
end

function VehicleService.SetLoadout(player: Player, loadout: Types.CarModLoadout): boolean
	local state = statesByUserId[player.UserId]
	if not state then
		return false
	end

	local carDef = CarCatalog.Get(loadout.CarId)
	local armorDef = PartCatalog.Get(loadout.Armor)
	local engineDef = PartCatalog.Get(loadout.Engine)
	local tiresDef = PartCatalog.Get(loadout.Tires)
	local coreDef = PartCatalog.Get(loadout.Core)

	if
		not carDef
		or not armorDef
		or armorDef.Slot ~= "Armor"
		or not engineDef
		or engineDef.Slot ~= "Engine"
		or not tiresDef
		or tiresDef.Slot ~= "Tires"
		or not coreDef
		or coreDef.Slot ~= "Core"
	then
		return false
	end

	state.Loadout = {
		CarId = carDef.Id,
		Armor = armorDef.Id,
		Engine = engineDef.Id,
		Tires = tiresDef.Id,
		Core = coreDef.Id,
	}
	state.Element = carDef.Element

	if state.IsSummoned then
		local existingModel = modelsByUserId[player.UserId]
		local previousPivot = if existingModel then existingModel:GetPivot() else nil
		spawnCarModel(player, state, previousPivot)
	end

	syncPlayerState(player, state)
	return true
end

function VehicleService.SummonCar(player: Player): boolean
	local state = statesByUserId[player.UserId]
	if not state then
		return false
	end
	if state.IsSummoned then
		return false
	end

	state.IsSummoned = true
	if state.Health <= 0 then
		state.Health = state.MaxHealth
		state.BoostEnergy = state.MaxBoostEnergy
		state.Parts = createFullPartIntegrity()
	end
	state.IsBoosting = false
	state.ShieldActive = false
	state.ShieldExpiresAt = 0
	boostExpiresAtByUserId[player.UserId] = nil

	spawnCarModel(player, state, nil)
	syncPlayerState(player, state)
	return true
end

function VehicleService.RecallCar(player: Player): boolean
	local state = statesByUserId[player.UserId]
	if not state or not state.IsSummoned then
		return false
	end

	state.IsSummoned = false
	state.IsBoosting = false
	state.ShieldActive = false
	state.ShieldExpiresAt = 0
	boostExpiresAtByUserId[player.UserId] = nil

	destroyCarModel(player.UserId)
	syncPlayerState(player, state)
	return true
end

function VehicleService.ActivateBoost(player: Player): boolean
	local state = statesByUserId[player.UserId]
	if not state or not state.IsSummoned then
		return false
	end
	if state.BoostEnergy < Config.Vehicle.BoostCost then
		return false
	end

	state.BoostEnergy = math.max(0, state.BoostEnergy - Config.Vehicle.BoostCost)
	state.IsBoosting = true
	boostExpiresAtByUserId[player.UserId] = os.clock() + BOOST_DURATION_SECONDS

	syncPlayerState(player, state)
	return true
end

function VehicleService.ToggleShield(player: Player): boolean
	local state = statesByUserId[player.UserId]
	if not state or not state.IsSummoned then
		return false
	end

	if state.ShieldActive then
		state.ShieldActive = false
		state.ShieldExpiresAt = 0
	else
		state.ShieldActive = true
		state.ShieldExpiresAt = os.clock() + Config.Vehicle.ShieldDuration
	end

	syncPlayerState(player, state)
	return true
end

function VehicleService.ApplyDamage(
	targetUserId: number,
	rawDamage: number,
	targetSlot: Types.PartSlot?
): (number, number, boolean)
	local state = statesByUserId[targetUserId]
	if not state or not state.IsSummoned or rawDamage <= 0 then
		return 0, if state then state.Health else 0, false
	end

	local now = os.clock()
	if state.ShieldActive and now >= state.ShieldExpiresAt then
		state.ShieldActive = false
		state.ShieldExpiresAt = 0
	end

	local armorMult = 1.0
	if state.Parts.Armor < 30 then
		armorMult = 1.4
	elseif state.Parts.Armor < 70 then
		armorMult = 1.2
	end

	local effectiveDamage = math.max(1, math.floor(rawDamage * armorMult + 0.5))
	if state.ShieldActive then
		effectiveDamage = math.max(1, math.floor(effectiveDamage * 0.5 + 0.5))
	end

	local damagedSlot: Types.PartSlot = targetSlot or "Armor"
	local partLoss = math.max(5, math.floor(effectiveDamage * 1.1 + 0.5))
	if damagedSlot == "Armor" then
		state.Parts.Armor = math.max(0, state.Parts.Armor - partLoss)
	elseif damagedSlot == "Engine" then
		state.Parts.Engine = math.max(0, state.Parts.Engine - partLoss)
	elseif damagedSlot == "Core" then
		state.Parts.Core = math.max(0, state.Parts.Core - partLoss)
	elseif damagedSlot == "Tires" then
		state.Parts.Tires = math.max(0, state.Parts.Tires - partLoss)
	end

	state.Health = math.max(0, state.Health - effectiveDamage)
	local eliminated = state.Health <= 0
	if eliminated then
		state.IsSummoned = false
		state.IsBoosting = false
		state.ShieldActive = false
		state.ShieldExpiresAt = 0
		boostExpiresAtByUserId[targetUserId] = nil
		destroyCarModel(targetUserId)
	end

	syncByUserId(targetUserId, state)
	return effectiveDamage, state.Health, eliminated
end

function VehicleService.Step(dt: number)
	local now = os.clock()

	for userId, state in pairs(statesByUserId) do
		local stateChanged = false
		local boostRegenChanged = false

		local boostExpiresAt = boostExpiresAtByUserId[userId]
		if state.IsBoosting and boostExpiresAt and now >= boostExpiresAt then
			state.IsBoosting = false
			boostExpiresAtByUserId[userId] = nil
			stateChanged = true
		end

		if state.ShieldActive and now >= state.ShieldExpiresAt then
			state.ShieldActive = false
			state.ShieldExpiresAt = 0
			stateChanged = true
		end

		if state.IsSummoned and not state.IsBoosting and state.BoostEnergy < state.MaxBoostEnergy then
			local nextBoost = math.min(
				state.MaxBoostEnergy,
				state.BoostEnergy + Config.Vehicle.BoostRegenPerSecond * dt
			)
			if nextBoost ~= state.BoostEnergy then
				state.BoostEnergy = nextBoost
				if state.BoostEnergy >= state.MaxBoostEnergy then
					stateChanged = true
					lastBoostSyncAtByUserId[userId] = now
				else
					local lastSync = lastBoostSyncAtByUserId[userId] or 0
					if (now - lastSync) >= BOOST_REGEN_SYNC_INTERVAL then
						boostRegenChanged = true
						lastBoostSyncAtByUserId[userId] = now
					end
				end
			end
		end

		if stateChanged or boostRegenChanged then
			syncByUserId(userId, state)
		end
	end
end

return VehicleService
