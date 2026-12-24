-- Keep only your personal input overrides here. Uncommented settings below
-- replace Omarchy's defaults.

-- Keyboard layout and options.
-- See https://wiki.hypr.land/Configuring/Basics/Variables/#input
hl.config({
	input = {
		-- Use multiple keyboard layouts and switch between them with Left Alt + Right Alt.
		-- kb_layout = "us,dk,eu",
		-- kb_options = "compose:caps,shift:both_capslock_cancel,grp:alts_toggle",

		-- Use a specific keyboard variant if needed (e.g. intl for international keyboards).
		-- kb_variant = "intl",

		-- Change speed of keyboard repeat.
		-- repeat_rate = 40,
		-- repeat_delay = 250,

		-- Start with numlock on by default.
		numlock_by_default = true,

		-- Increase sensitivity for mouse/trackpad (default: 0).
		-- sensitivity = 0.35,

		-- Turn off mouse acceleration (default: adaptive).
		-- accel_profile = "flat",

		touchpad = {
			-- Use natural (inverse) scrolling.
			natural_scroll = true,

			-- Use two-finger clicks for right-click instead of lower-right corner.
			clickfinger_behavior = true,

			-- Control the speed of your scrolling.
			scroll_factor = 0.4,

			-- Enable the touchpad while typing.
			disable_while_typing = false,

			-- Left-click-and-drag with three fingers.
			-- drag_3fg = 1,
		},
	},
})
hl.device({
	name = "logitech-usb-ps/2-optical-mouse",
	sensitivity = 1,
})

-- DS4 touchpad used for aiming: flat accel (it reports no resolution, so the adaptive curve is wrong).
hl.device({
	name = "wireless-controller-touchpad",
	accel_profile = "flat",
	sensitivity = 0.3,
})

-- App-specific touchpad scroll speeds.
-- o.window("(Alacritty|kitty|foot)", { scroll_touchpad = 1.5 })
-- o.window("com.mitchellh.ghostty", { scroll_touchpad = 0.2 })

-- Enable touchpad gestures for changing workspaces.
-- See https://wiki.hypr.land/Configuring/Advanced-and-Cool/Gestures/
hl.gesture({ fingers = 3, direction = "horizontal", action = "workspace" })

--------------------------------------------------------------------
-- Vertical swipe -> volume / brightness
--------------------------------------------------------------------

local swipe_path = os.getenv("XDG_RUNTIME_DIR") .. "/swipe-control"
local function bind_vertical(fingers, units_per_percent)
	local id, position, last, velocity
	local function send(glide)
		local file = io.open(swipe_path, "w")
		if file then
			file:write(id, " ", fingers, " ", position, " ", glide, "\n")
			file:close()
		end
	end
	local function update(e)
		local step = -e.delta.y / units_per_percent
		local dt = e.time_ms - last
		if dt > 60 or step * velocity < 0 then velocity = 0 end
		if dt > 0 and dt <= 60 then
			local weight = 1 - math.exp(-dt / 25)
			velocity = velocity + weight * (step / dt - velocity)
		end
		position, last = position + step, e.time_ms
		send(0)
	end
	local function finish(e)
		-- Only flicks coast; stopping before lift keeps fine adjustments exact.
		local age = e.time_ms - last
		if e.cancelled or age < 0 or age >= 55 then return end
		local speed = math.max(0, math.abs(velocity) - 0.025)
		local glide = math.min(2, speed * 20) * (1 - age / 55)
		if glide > 0.05 then send(velocity < 0 and -glide or glide) end
	end
	hl.gesture({
		fingers = fingers, direction = "vertical",
		action = {
			start = function(e)
				id = tostring(e.time_ms) .. ":" .. fingers
				position, last, velocity = 0, e.time_ms, 0
				update(e)
			end,
			update = update,
			finish = finish,
		},
	})
end

bind_vertical(3, 8)  -- volume
bind_vertical(4, 10) -- brightness

local function focus_monitor(direction)
	hl.dispatch(hl.dsp.focus({ monitor = direction }))
end

local function move_window_to_monitor(direction)
	hl.dispatch(hl.dsp.window.move({ monitor = direction }))
end

-- Focus another monitor while holding Super.
hl.gesture({
	fingers = 3,
	direction = "left",
	mods = "SUPER",
	action = function()
		focus_monitor("+1")
	end,
})
hl.gesture({
	fingers = 3,
	direction = "right",
	mods = "SUPER",
	action = function()
		focus_monitor("-1")
	end,
})

-- Move the active window (and focus) to another monitor while holding Super.
hl.gesture({
	fingers = 4,
	direction = "left",
	mods = "SUPER",
	action = function()
		move_window_to_monitor("r")
	end,
})
hl.gesture({
	fingers = 4,
	direction = "right",
	mods = "SUPER",
	action = function()
		move_window_to_monitor("l")
	end,
})

-- Focus another monitor with four-finger horizontal swipes.
hl.gesture({
	fingers = 4,
	direction = "left",
	action = function()
		focus_monitor("r")
	end,
})
hl.gesture({
	fingers = 4,
	direction = "right",
	action = function()
		focus_monitor("l")
	end,
})

-- Enable touchpad gestures for moving focus (helpful on scrolling layout).
-- hl.gesture({ fingers = 3, direction = "left", action = function() hl.dispatch(hl.dsp.focus({ direction = "l" })) end })
-- hl.gesture({ fingers = 3, direction = "right", action = function() hl.dispatch(hl.dsp.focus({ direction = "r" })) end })
