--!strict

local Players = game:GetService("Players")
local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Types = require(Shared:WaitForChild("Types"))

local BOOST_DURATION_SECONDS = 1.5
local BOOST_REGEN_SYNC_INTERVAL = 0.5

local VehicleService = {}

local statesByUserId: { [number]: Types.CarRuntimeState } = {}
local boostExpiresAtByUserId: { [number]: number } = {}
local lastBoostSyncAtByUserId: { [number]: number } = {}
local carStateEvent: RemoteEvent? = nil

local function cloneDefaultLoadout(): Types.CarModLoadout
	return {
		Chassis = Config.DefaultLoadout.Chassis,
		Weapon = Config.DefaultLoadout.Weapon,
		Booster = Config.DefaultLoadout.Booster,
		Armor = Config.DefaultLoadout.Armor,
	}
end

local function cloneState(state: Types.CarRuntimeState): Types.CarRuntimeState
	return {
		OwnerUserId = state.OwnerUserId,
		IsSummoned = state.IsSummoned,
		Health = state.Health,
		MaxHealth = state.MaxHealth,
		BoostEnergy = state.BoostEnergy,
		MaxBoostEnergy = state.MaxBoostEnergy,
		IsBoosting = state.IsBoosting,
		ShieldActive = state.ShieldActive,
		ShieldExpiresAt = state.ShieldExpiresAt,
		Loadout = {
			Chassis = state.Loadout.Chassis,
			Weapon = state.Loadout.Weapon,
			Booster = state.Loadout.Booster,
			Armor = state.Loadout.Armor,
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

function VehicleService.Init()
	carStateEvent = Remotes.GetEvent(Remotes.RemoteNames.CarStateUpdate)
end

function VehicleService.RegisterPlayer(player: Player)
	local userId = player.UserId
	local state: Types.CarRuntimeState = {
		OwnerUserId = userId,
		IsSummoned = false,
		Health = Config.Vehicle.BaseMaxHealth,
		MaxHealth = Config.Vehicle.BaseMaxHealth,
		BoostEnergy = Config.Vehicle.MaxBoostEnergy,
		MaxBoostEnergy = Config.Vehicle.MaxBoostEnergy,
		IsBoosting = false,
		ShieldActive = false,
		ShieldExpiresAt = 0,
		Loadout = cloneDefaultLoadout(),
	}

	statesByUserId[userId] = state
	boostExpiresAtByUserId[userId] = nil
	lastBoostSyncAtByUserId[userId] = nil
	syncPlayerState(player, state)
end

function VehicleService.UnregisterPlayer(player: Player)
	local userId = player.UserId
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
	end
	state.IsBoosting = false
	state.ShieldActive = false
	state.ShieldExpiresAt = 0
	boostExpiresAtByUserId[player.UserId] = nil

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

function VehicleService.ApplyDamage(targetUserId: number, rawDamage: number): (number, number, boolean)
	local state = statesByUserId[targetUserId]
	if not state or not state.IsSummoned or rawDamage <= 0 then
		return 0, if state then state.Health else 0, false
	end

	local now = os.clock()
	if state.ShieldActive and now >= state.ShieldExpiresAt then
		state.ShieldActive = false
		state.ShieldExpiresAt = 0
	end

	local effectiveDamage = rawDamage
	if state.ShieldActive then
		effectiveDamage = math.max(1, math.floor(rawDamage * 0.5 + 0.5))
	end

	state.Health = math.max(0, state.Health - effectiveDamage)
	local eliminated = state.Health <= 0
	if eliminated then
		state.IsSummoned = false
		state.IsBoosting = false
		state.ShieldActive = false
		state.ShieldExpiresAt = 0
		boostExpiresAtByUserId[targetUserId] = nil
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
