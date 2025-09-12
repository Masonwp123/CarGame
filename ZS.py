import pygame, simpleGE, random

class InfoLabel(simpleGE.Label):
    
    def __init__(self):
        super().__init__()
        self.font = pygame.font.Font("freesansbold.ttf", 15)
        self.center = ((320, 50))
        self.size = ((650, 30))
        self.text = "Press space to shoot and q to quickturn.  Enjoy the tank controls!"
        
class ScoreLabel(simpleGE.Label):
    
    def __init__(self):
        super().__init__()
        self.font = pygame.font.Font("freesansbold.ttf", 20)
        self.center = ((50, 75))
        self.size = ((100, 30))
        self.text = "Score: 0"
        self.score = 0
        
    def updateValue(self, score):
        self.score = score
        self.text = f"Score: {self.score}"
        
    def appendValue(self):
        self.updateValue(self.score + 1)

class HealthLabel(simpleGE.Label):
    
    def __init__(self, parent):
        super().__init__()
        self.parent = parent
        self.font = pygame.font.Font("freesansbold.ttf", 20)
        self.center = ((90, 100))
        self.size = ((150, 30))
        self.text = ""
        
    def process(self):
        self.text = f"Health: {self.parent.health}/{self.parent.maxHealth}"

class HitParticle(simpleGE.Sprite):
    
    def __init__(self, scene):
        super().__init__(scene)
        self.colorRect("white", (8, 8))
        
        # In Frames
        self.lifetime = 0
        self.hide()
        
    def process(self):
        if self.visible and self.lifetime > 0:
            self.lifetime -= 1
            
            if self.lifetime <= 0:
                self.hide()
            
    def hit(self, position):
        self.show()
        self.position = position
        self.imageAngle = random.randint(0, 360)
        self.moveAngle = self.imageAngle
        self.lifetime = 20

class Enemy(simpleGE.Sprite):
    
    def __init__(self, scene, target):
        super().__init__(scene)
        self.target = target
        self.colorRect("white", (25, 25))
        self.setBoundAction(self.CONTINUE)
        
        self.accel = 1.25
        self.hitAccel = 0.35
        
        self.maxHealth = 10.0
        self.hitTimer = 0
        
        self.reset()
        
    def process(self):
        self.setAngle(self.dirTo(self.target.position))
        
        if self.collidesWith(self.target):
            self.target.health -= 1
        
        if self.hitTimer > 0:
            self.hitTimer -= 1
            self.speed = self.hitAccel
            return
        self.speed = self.accel
        
    def reset(self):
        self.health = self.maxHealth
        
        scrWidth = self.screen.get_width()
        scrHeight = self.screen.get_height()
            
        minRadius = max(scrWidth, scrHeight)
        spawnRadius = random.randint(minRadius + 25, minRadius + 150)
        spawnDirection = random.randint(0, 360) * PI / 180
                
        self.x = cos(spawnDirection) * spawnRadius + scrWidth / 2
        self.y = sin(spawnDirection) * spawnRadius + scrHeight / 2
        
    def hit(self, weapon):
        self.health -= weapon.damage * (random.randint(75, 100) / 100.0)
        self.hitTimer = 80
        
        if self.health <= 0.0:
            self.scene.scoreLabel.appendValue()
            self.reset()

class Bullet(simpleGE.Sprite):
    
    def __init__(self, scene, parent):
        super().__init__(scene)
        self.parent = parent
        self.colorRect("white", (5, 1))
        
        self.hitParticle = HitParticle(self.scene)
        self.scene.sprites.append(self.hitParticle)
        
        # The number of steps between bullet positions to check
        self.steps = 50
        
        self.hide()
                    
    def fire(self, weapon):
        self.show()
        self.weapon = weapon
        self.position = self.parent.position
        self.imageAngle = self.parent.imageAngle + (random.random() * 2.0 - 1.0) * (self.weapon.spreadInDegrees / 2.0)
        self.moveAngle = self.imageAngle
        self.speed = random.randint(20, 40)
        
    def hit(self, position):
        self.hitParticle.hit(position)
        self.hide()
        self.speed = 0
        
    def update(self):
        super().update()
        
        if self.visible:
            
            nextPosX = self.rect.center[0]
            nextPosY = self.rect.center[1]
            nextRect = self.rect
            
            stepDx = self.dx / self.steps
            stepDy = self.dy / self.steps
            
            for step in range(self.steps):
                if not self.visible: break
                nextPosX += stepDx
                nextPosY += stepDy
                
                nextRect.center = (nextPosX, nextPosY)
                                                
                for enemy in self.scene.enemies:
                    if nextRect.colliderect(enemy.rect):
                        enemy.hit(self.weapon)
                        self.hit((nextPosX, nextPosY))
                        break
                                
    def checkBounds(self):
        # ignore boundaries if we are hidden
        if self.visible:
            scrWidth = self.screen.get_width()
            scrHeight = self.screen.get_height()
            
            #create variables to simplify checking
            offRight = offLeft = offTop = offBottom = offScreen = False
            
            if self.x > scrWidth:
                offRight = True
            if self.x < 0:
                offLeft = True
            if self.y > scrHeight:
                offBottom = True
            if self.y < 0:
                offTop = True
                
            if offRight or offLeft or offTop or offBottom:
                self.hide()
                self.speed = 0

# Simple class for holding weapon logic
class Weapon:
    
    def __init__(self):
        self.damage = 0
        self.auto = True
        self.spreadInDegrees = 15

class Player(simpleGE.Sprite):
    
    def __init__(self, scene):
        super().__init__(scene)
        self.setImage("car.png")
        self.setSize(30, 20)
        self.position = (200, 200)
        
        self.maxHealth = 100
        self.health = self.maxHealth
        
        self.accel = 1.25
        self.sprintAccel = 2.5
        self.rAccel = 0.75
        self.drag = 0.5
        self.turnRate = 5
        self.quickTurnRate = 35
        self.turning = 0
        
        self.NUM_BULLETS = 100
        self.currentBullet = 0
        self.bullets = []
        for i in range(self.NUM_BULLETS):
            self.bullets.append(Bullet(self.scene, self))
            
        self.scene.sprites.append(self.bullets)
        
        self.pistol = Weapon()
        self.pistol.damage = 2.5
        self.weapon = self.pistol
        
    def process(self):
        super().process()
        
        if self.weapon.auto:
            if self.isKeyPressed(pygame.K_SPACE):
                    self.currentBullet += 1
                    if self.currentBullet >= self.NUM_BULLETS:
                        self.currentBullet = 0
                    self.bullets[self.currentBullet].fire(self.weapon)
        
        if self.health < 0:
            print("Game Over!")
            self.scene.stop()
                
        if self.turning > 0:
            if self.turning < 1:
                self.turnBy(self.quickTurnRate * self.turning)
                self.turning = 0
            else:
                self.turnBy(self.quickTurnRate)
                self.turning -= 1
            return
        
        if self.isKeyPressed(pygame.K_a):
            self.turnBy(self.turnRate)
        if self.isKeyPressed(pygame.K_d):
            self.turnBy(-self.turnRate)
            
        self.speedAngleFromVector()
        
        self.walkSpeed = self.accel
        if self.isKeyPressed(pygame.K_LSHIFT):
            self.walkSpeed = self.sprintAccel
        
        if self.isKeyPressed(pygame.K_w):
            self.addForce(self.walkSpeed, self.imageAngle)
        if self.isKeyPressed(pygame.K_s):
            self.addForce(self.rAccel, 180 + self.imageAngle)
            
        self.speedAngleFromVector()
            
        self.speed *= (1 - self.drag)
        
    def checkBounds(self):
        
        if self.visible:
            scrWidth = self.screen.get_width()
            scrHeight = self.screen.get_height()
            
            #create variables to simplify checking
            offRight = offLeft = offTop = offBottom = offScreen = False
            
            if self.x > scrWidth:
                self.x = scrWidth
                self.dx = 0
            if self.x < 0:
                self.x = 0
                self.dx = 0
            if self.y > scrHeight:
                self.y = scrHeight
                self.dy = 0
            if self.y < 0:
                self.y = 0
                self.dy = 0
                    
    def processEvent(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_q:
                self.turning = 180 / self.quickTurnRate
                
            if not self.weapon.auto:
                if event.key == pygame.K_SPACE:
                    self.currentBullet += 1
                    if self.currentBullet >= self.NUM_BULLETS:
                        self.currentBullet = 0
                    self.bullets[self.currentBullet].fire(self.weapon)
            
class Game(simpleGE.Scene):
    
    def __init__(self):
        super().__init__()
        self.sprites = []
        self.player = Player(self)
        self.sprites.append(self.player)
        
        self.NUM_ENEMIES = 25
        self.enemies = []
        for i in range(self.NUM_ENEMIES):
            self.enemies.append(Enemy(self, self.player))
            
        self.sprites.append(self.enemies)
        
        self.scoreLabel = ScoreLabel()
        
        self.sprites.append(self.scoreLabel)
        
        self.healthLabel = HealthLabel(self.player)
        
        self.sprites.append(self.healthLabel)
        
        self.infoLabel = InfoLabel()
        
        self.sprites.append(self.infoLabel)
        
    def processEvent(self, event):
        super().processEvent(event)
        self.player.processEvent(event)
        
def main():
    scene = Game()
    scene.start()
    
main()
