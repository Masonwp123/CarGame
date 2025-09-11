# Game with shooting car

## Labels

**InfoLabel** shows some information for the game,
like how to shoot and quickturn

**ScoreLabel** shows the player's current score, 
updated everytime an enemy is killed and incremented by 1

**HealthLabel** shows the player's current health,
which decreases by 1 for every frame a zombie collides with
the player.  Updates every frame to it's target's health.

## Sprites

**HitParticle** a simple particle which hides itself when it's lifetime elapses.  
it appears everytime an enemy is hit by a bullet.

The *hit* function shows the sprite, gives it a position and random angle, and a lifetime of 20 frames.

During *process*, the lifetime ticks down, and upon reaching 0 it hides itself.

**Enemy** is a simple enemy that moves toward the player and causes damage upon contact.

In *process* the enemy sets its angle to the direction from itself to the player, and moves in that direction.
It also slows itself down with a hit timer.

The *hit* function lowers itself by the weapon damage and a random number between 0.75 and 1.00.
It also sets a hit timer for 80 frames, which is how many frames the enemy slows down for after its hit.

If health goes below 0, the score label is imcremened and the enemy is reset.

The *reset* function sets enemies to max health, and a random position in a circle offscreen.

**Bullet** is a class that represents a flying bullet.  It is a simple color rect that gets shot in a random direction.

In *fire* its sets the direction to the player and speed to 50.

in *hit* it shows the bullet's hit particle and hides it.

In *update* the logic for bullet collisions is run.
It has logic for a simple form of raycasting.

The bullet has a specified number of steps it checks between frames.  It calculates the movement from the previous frame divided by the step, 
and then adds its current position to get the next position.  It then checks for collisions with the enemies.

The bullet does this for 50 times by default.  Doing this ensures that the hit registers, and that the particle is roughly where the bullet will hit.

**Weapon** is a class just for holding data about the current weapon.
It currently only has a damage attribute.

**Player** is one of the simpler classes, as all it does is move the player and fire bullets.

*__init__* has a number of attributes, such as accel, and sprintAccel, as well as housing the bullets in a list.
NUM_BULLETS is by default 100.
The player has a default weapon called pistol with 2.5 damage.

*process* checks for health, and if the health is lower than 0 it stops the game.
It also does the quickturn logic, by checking if turning, then moving by a set amount every frame.

Process also does the turning and movement logic.

*processEvent* has two keydown events, q and space.  q initiates a quickturn, and space fires a bullet.

**Game** is a class that has initialization logic for the player and all enemies.
By default game spawns 5 enemies.
Game also contains the labels that are presented onscreen.