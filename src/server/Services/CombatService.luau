--!strict

local ReplicatedStorage = game:GetService("ReplicatedStorage")

local Shared = ReplicatedStorage:WaitForChild("Shared")
local Config = require(Shared:WaitForChild("Config"))
local Remotes = require(Shared:WaitForChild("Remotes"))
local Types = require(Shared:WaitForChild("Types"))

type VehicleServiceApi = {
	GetState: (player: Player) -> Types.CarRuntimeState?,
	GetStateByUserId: (userId: number) -> Types.CarRuntimeState?,
	ApplyDamage: (targetUserId: number, rawDamage: number, targetSlot: Types.PartSlot?) -> (number, number, boolean),
}

local CombatService = {}

local vehicleServiceRef: VehicleServiceApi? = nil
local combatEvent: RemoteEvent? = nil

function CombatService.Init(vehicleService: VehicleServiceApi)
	vehicleServiceRef = vehicleService
	combatEvent = Remotes.GetEvent(Remotes.RemoteNames.CombatEvent)
end

-- Spatial raycast/projectile hit validation will connect here once 3D car & weapon assemblies are built.
function CombatService.HandleWeaponFire(attacker: Player, targetUserId: number?): boolean
	if not vehicleServiceRef or not combatEvent then
		return false
	end

	local attackerState = vehicleServiceRef.GetState(attacker)
	if not attackerState or not attackerState.IsSummoned then
		return false
	end

	if typeof(targetUserId) ~= "number" or targetUserId == attacker.UserId then
		return false
	end

	local targetState = vehicleServiceRef.GetStateByUserId(targetUserId)
	if not targetState or not targetState.IsSummoned then
		return false
	end

	local appliedDamage, remainingHealth, eliminated = vehicleServiceRef.ApplyDamage(
		targetUserId,
		Config.Vehicle.WeaponBaseDamage
	)
	if appliedDamage <= 0 then
		return false
	end

	local damagePayload: Types.CombatEventPayload = {
		EventType = "Damage",
		AttackerUserId = attacker.UserId,
		TargetUserId = targetUserId,
		Damage = appliedDamage,
		RemainingHealth = remainingHealth,
	}
	combatEvent:FireAllClients(damagePayload)

	if eliminated then
		local eliminationPayload: Types.CombatEventPayload = {
			EventType = "Elimination",
			AttackerUserId = attacker.UserId,
			TargetUserId = targetUserId,
			Damage = appliedDamage,
			RemainingHealth = 0,
		}
		combatEvent:FireAllClients(eliminationPayload)
	end

	return true
end

return CombatService
