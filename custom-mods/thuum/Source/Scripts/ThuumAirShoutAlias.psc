Scriptname ThuumAirShoutAlias extends ReferenceAlias
{Thu'um: lets the player shout while jumping or falling.
On the ground nothing changes - the engine handles the shout as usual.
In the air we slide an invisible collision plate under the player's feet so the
engine sees solid ground, then re-press the Shout key for the player. The game then
performs a completely normal shout: vanilla spells, animation, voice and cooldown.}

Activator Property PlatformBase Auto
{Invisible collision plate (markers\misc\invisiblecollision01.nif).}

Float Property PlatformLifetime = 1.0 Auto
{Seconds the plate stays after the shout starts (long enough for Whirlwind Sprint to take off).}

Float Property LandTimeout = 0.8 Auto
{Max seconds to wait for the engine to register the landing before re-pressing the key.}

Float Property PlatformScale = 3.0 Auto
{Size multiplier for the plate.}

Float Property PlateHeight = 16.0 Auto
{Height of the unscaled plate (its origin is at the bottom). The plate is placed entirely below the feet.}

Shout Property WhirlwindSprintShout Auto
{Vanilla Whirlwind Sprint.}

Float Property SprintShoutDash = 0.6 Auto
{Seconds after releasing Shout before the run state is ended (about the length of the dash).}

Int shoutKey = -1
Bool busy = False
Bool keyHeld = False
Bool injected = False
ObjectReference platform = None

Event OnInit()
	Setup()
EndEvent

Event OnPlayerLoadGame()
	busy = False
	injected = False
	Cleanup()
	Setup()
EndEvent

Function Setup()
	UnregisterForAllControls()
	RegisterForControl("Shout")
EndFunction

Bool Function IsAirborne(Actor akActor)
	Return akActor.GetAnimationVariableBool("bInJumpState")
EndFunction

Event OnControlDown(String control)
	If control != "Shout"
		Return
	EndIf
	keyHeld = True
	If busy || Utility.IsInMenuMode()
		Return
	EndIf
	Actor player = GetActorReference()
	If !player || !IsAirborne(player) || player.IsSwimming() || player.IsOnMount()
		Return
	EndIf
	If player.GetEquippedShout() == None || player.GetVoiceRecoveryTime() > 0.0
		Return
	EndIf

	busy = True
	injected = False
	shoutKey = Input.GetMappedKey("Shout")

	; invisible plate right under the feet, level with the world, enlarged so it still
	; catches the player while they keep moving through the air
	platform = player.PlaceAtMe(PlatformBase, 1, False, True)
	platform.SetScale(PlatformScale)
	platform.SetAngle(0.0, 0.0, player.GetAngleZ())  ; long side along the facing direction
	Float plateZ = player.GetPositionZ() - PlateHeight * PlatformScale - 1.0
	platform.SetPosition(player.GetPositionX(), player.GetPositionY(), plateZ)
	platform.EnableNoWait()

	; let the engine notice the landing; keep the plate under the feet while we wait,
	; so moving (WASD, sprint) in the air does not carry the player past it
	Float waited = 0.0
	While IsAirborne(player) && waited < LandTimeout
		; follow horizontally only; the height stays put so the player can actually land on it
		platform.SetPosition(player.GetPositionX(), player.GetPositionY(), plateZ)
		Utility.Wait(0.02)
		waited += 0.02
	EndWhile

	If shoutKey < 0 || IsAirborne(player)
		; never landed (or no key bound): do nothing rather than press a key the game would ignore
		FinishSoon()
		Return
	EndIf

	injected = True
	If keyHeld
		; the player is still holding the key: start a real hold so the word count follows the player's hold time
		Input.HoldKey(shoutKey)
	Else
		; the key was already released: a quick tap gives a one-word shout, same as on the ground
		Input.TapKey(shoutKey)
		injected = False
		FinishSoon()
	EndIf
EndEvent

Event OnControlUp(String control, Float holdTime)
	If control != "Shout"
		Return
	EndIf
	keyHeld = False
	If busy && injected
		injected = False
		Input.ReleaseKey(shoutKey)
		FinishSoon()
	EndIf
	FinishSprintShout()
EndEvent

; Whirlwind Sprint speaks its first word when the shout starts and the remaining words when the
; dash ends. With Sprint held, the dash flows straight into running, so the game keeps waiting
; and only says the rest once you let go of Sprint. Ending the run state right after the dash
; lets the shout finish at once; with Sprint still held the run resumes immediately.
Function FinishSprintShout()
	Actor player = GetActorReference()
	If !player || !WhirlwindSprintShout || player.GetEquippedShout() != WhirlwindSprintShout
		Return
	EndIf
	Utility.Wait(SprintShoutDash)
	If player.IsSprinting()
		Debug.SendAnimationEvent(player, "SprintStop")
	EndIf
EndFunction

Function FinishSoon()
	RegisterForSingleUpdate(PlatformLifetime)
EndFunction

Event OnUpdate()
	Cleanup()
	busy = False
EndEvent

Function Cleanup()
	If platform
		platform.Disable()
		platform.Delete()
		platform = None
	EndIf
EndFunction
