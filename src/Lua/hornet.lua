-- Hornet (Hollow Knight: Silksong) for SRB2 v2.2
-- Movement core: Swift Step sprint, Faydown Cloak double jump, plus the
-- built-in Knuckles glide / wall cling / wall climb (Drifter's Cloak and
-- Cling Grip). All tuning values live in the constants below.

local SKIN_NAME = "hornet"

local SWIFT_STEP_SPEED = 64 * FRACUNIT -- top speed while sprinting
local SWIFT_STEP_ACCEL = 2 * FRACUNIT  -- speed added per tic while sprinting
local DOUBLE_JUMP_SPEED = 9 * FRACUNIT -- vertical speed given by the double jump
local AFTERIMAGE_EVERY = 3             -- tics between sprint afterimages

-- State names, with fallbacks in case a state does not exist
local STATE_GLIDE = S_PLAY_GLIDE or -1
local STATE_CLIMB = S_PLAY_CLIMB or -1
local STATE_CLING = S_PLAY_CLING or -1

local state = {}

local function getstate(player)
	local s = state[player]
	if not s then
		s = { doublejumped = false, prevjump = false, tics = 0 }
		state[player] = s
	end
	return s
end

local function isHornet(player)
	local mo = player.mo
	return mo and mo.skin == SKIN_NAME
end

addHook("PlayerSpawn", function(player)
	local s = getstate(player)
	s.doublejumped = false
	s.prevjump = false
	s.tics = 0
end)

addHook("PlayerThink", function(player)
	if not isHornet(player) then return end
	if player.playerstate ~= PST_LIVE then return end

	local mo = player.mo
	local s = getstate(player)

	local buttons = player.cmd.buttons or 0
	local jump = (buttons & BT_JUMP) ~= 0
	local spin = (buttons & BT_SPIN) ~= 0

	local onground = P_IsObjectOnGround(mo)

	-- landing gives the double jump back
	if onground then
		s.doublejumped = false
	end

	-- Faydown Cloak: one extra jump in the air, as long as Hornet is not
	-- currently gliding, climbing or clinging to a wall.
	if jump and not s.prevjump and not onground and not s.doublejumped
		and mo.state ~= STATE_GLIDE and mo.state ~= STATE_CLIMB
		and mo.state ~= STATE_CLING
	then
		mo.momz = DOUBLE_JUMP_SPEED
		s.doublejumped = true
		P_SpawnMobj(mo.x, mo.y, mo.z, MT_THOK)
	end

	-- Swift Step: hold Spin while moving forward on the ground to sprint.
	if onground and spin and player.cmd.forwardmove > 0 then
		local spd = P_AproxDistance(mo.momx, mo.momy)
		if spd > FRACUNIT and spd < SWIFT_STEP_SPEED then
			local k = FixedDiv(SWIFT_STEP_ACCEL, spd)
			mo.momx = mo.momx + FixedMul(mo.momx, k)
			mo.momy = mo.momy + FixedMul(mo.momy, k)
			s.tics = s.tics + 1
			if s.tics >= AFTERIMAGE_EVERY then
				s.tics = 0
				P_SpawnMobj(mo.x, mo.y, mo.z, MT_THOK)
			end
		end
	end

	s.prevjump = jump
end)
