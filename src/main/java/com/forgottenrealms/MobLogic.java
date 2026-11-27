package com.forgottenrealms;

import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.SpawnReason;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.boss.BossBar;
import net.minecraft.entity.boss.ServerBossBar;
import net.minecraft.entity.mob.MobEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.particle.ParticleEffect;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.particle.SimpleParticleType;
import net.minecraft.registry.Registries;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;

/** Shared AI / ability / boss-bar logic used by RealmsMob and RealmsSpider. */
public class MobLogic {
    private final MobEntity e;
    private final Defs.Mob d;
    private ServerBossBar bar;
    private final ParticleEffect particle;
    private int t;

    public MobLogic(MobEntity e) {
        this.e = e;
        Identifier id = Registries.ENTITY_TYPE.getId(e.getType());
        this.d = Defs.MOBS.get(id.getPath());
        Object p = Registries.PARTICLE_TYPE.get(Identifier.of(d.particle()));
        this.particle = p instanceof SimpleParticleType s ? s : ParticleTypes.CRIT;
        if (d.flying()) e.setNoGravity(true);
    }

    /** If this fails to compile on your mappings version, this is the ONE place that touches Entity#getEntityWorld. */
    private static World world(Entity en) { return en.getEntityWorld(); }

    public void tick() {
        if (!(world(e) instanceof ServerWorld sw)) return;
        t++;
        if (d.boss()) {
            if (bar == null) bar = new ServerBossBar(e.getDisplayName(), color(d.bar()), BossBar.Style.NOTCHED_10);
            bar.setPercent(e.getHealth() / e.getMaxHealth());
        }
        int k = d.boss() && e.getHealth() < e.getMaxHealth() * 0.5f ? 2 : 1; // enrage: abilities twice as often
        if (d.has("regen") && t % (40 / k) == 0 && e.getHealth() < e.getMaxHealth()) e.heal(d.boss() ? 4 : 1);
        LivingEntity tg = e.getTarget();
        if (d.flying()) fly(tg);
        if (tg == null || !tg.isAlive()) return;
        double dist = e.distanceTo(tg);
        if (d.has("bolt") && t % (70 / k) == 0 && dist < 20 && e.canSee(tg)) bolt(sw, tg);
        if (d.has("slam") && t % (110 / k) == 0 && dist < 5 + e.getScale()) slam(sw);
        if (d.has("teleport") && t % (130 / k) == 0 && dist > 5) teleport(sw, tg);
        if (d.has("leap") && t % (60 / k) == 0 && dist > 2.5 && dist < 9 && e.isOnGround()) leap(tg);
        if (d.has("summon") && d.boss() && t % (360 / k) == 0) summon(sw);
        if (d.has("aura") && t % (50 / k) == 0) aura(sw);
    }

    public void onHit(Entity target) {
        if (target instanceof LivingEntity le) Fx.apply(le, e, d.effect(), (float) d.dmg());
    }

    private void fly(LivingEntity tg) {
        Vec3d v = e.getVelocity();
        if (tg != null && tg.isAlive()) {
            double dx = tg.getX() - e.getX(), dy = tg.getEyeY() - e.getY() - 0.4, dz = tg.getZ() - e.getZ();
            double l = Math.sqrt(dx * dx + dy * dy + dz * dz);
            if (l > 2.2) {
                double s = 0.03 + e.getAttributeValue(EntityAttributes.MOVEMENT_SPEED) * 0.25;
                e.setVelocity(v.multiply(0.85).add(dx / l * s, dy / l * s, dz / l * s));
            } else e.setVelocity(v.multiply(0.8));
        } else {
            e.setVelocity(v.x * 0.9, Math.sin(t * 0.1) * 0.02, v.z * 0.9);
        }
    }

    private void bolt(ServerWorld sw, LivingEntity tg) {
        Vec3d a = e.getEyePos(), b = tg.getEyePos();
        int n = Math.max(1, (int) a.distanceTo(b));
        for (int i = 0; i < n; i++) {
            Vec3d p = a.lerp(b, i / (double) n);
            sw.spawnParticles(particle, p.x, p.y, p.z, 2, 0.05, 0.05, 0.05, 0.0);
        }
        tg.damage(sw, sw.getDamageSources().magic(), (float) (d.dmg() * 0.7));
        Fx.apply(tg, e, d.effect(), 0);
    }

    private void slam(ServerWorld sw) {
        double r = 4 + e.getScale();
        for (PlayerEntity p : sw.getEntitiesByClass(PlayerEntity.class, e.getBoundingBox().expand(r),
                pl -> pl.isAlive() && !pl.isSpectator() && pl.squaredDistanceTo(e) < r * r)) {
            p.damage(sw, sw.getDamageSources().mobAttack(e), (float) (d.dmg() * 0.8));
            Fx.apply(p, e, d.effect(), 0);
        }
        sw.spawnParticles(ParticleTypes.EXPLOSION, e.getX(), e.getY() + 0.2, e.getZ(), 6, r / 3, 0.1, r / 3, 0.0);
    }

    private void teleport(ServerWorld sw, LivingEntity tg) {
        Vec3d back = tg.getRotationVector().multiply(-2.5, 0, -2.5);
        double nx = tg.getX() + back.x, ny = tg.getY(), nz = tg.getZ() + back.z;
        Box nb = e.getBoundingBox().offset(nx - e.getX(), ny - e.getY(), nz - e.getZ());
        if (sw.isSpaceEmpty(e, nb)) {
            sw.spawnParticles(ParticleTypes.PORTAL, e.getX(), e.getY() + 1, e.getZ(), 20, 0.3, 0.6, 0.3, 0.1);
            e.requestTeleport(nx, ny, nz);
        }
    }

    private void leap(LivingEntity tg) {
        double dx = tg.getX() - e.getX(), dz = tg.getZ() - e.getZ();
        double l = Math.max(0.1, Math.sqrt(dx * dx + dz * dz));
        e.setVelocity(dx / l * 0.7, 0.45, dz / l * 0.7);
    }

    private void summon(ServerWorld sw) {
        String[] ms = d.minions().split(",");
        long near = sw.getEntitiesByClass(MobEntity.class, e.getBoundingBox().expand(24), m -> {
            Identifier id = Registries.ENTITY_TYPE.getId(m.getType());
            Defs.Mob md = Defs.MOBS.get(id.getPath());
            return m != e && id.getNamespace().equals(ForgottenRealms.MOD_ID) && md != null && !md.boss();
        }).size();
        if (near >= 6) return;
        for (int i = 0; i < 2; i++) {
            EntityType<?> et = Registries.ENTITY_TYPE.get(Identifier.of(ForgottenRealms.MOD_ID, ms[e.getRandom().nextInt(ms.length)]));
            BlockPos bp = e.getBlockPos().add(e.getRandom().nextInt(7) - 3, 0, e.getRandom().nextInt(7) - 3);
            et.spawn(sw, bp, SpawnReason.MOB_SUMMONED);
        }
    }

    private void aura(ServerWorld sw) {
        for (PlayerEntity p : sw.getEntitiesByClass(PlayerEntity.class, e.getBoundingBox().expand(6),
                pl -> pl.isAlive() && !pl.isSpectator())) Fx.apply(p, e, d.effect(), 0);
        sw.spawnParticles(particle, e.getX(), e.getY() + 1, e.getZ(), 12, 2.5, 0.8, 2.5, 0.0);
    }

    // ---- boss bar plumbing (called from the entity classes)
    public void startTracking(ServerPlayerEntity p) {
        if (d.boss()) {
            if (bar == null) bar = new ServerBossBar(e.getDisplayName(), color(d.bar()), BossBar.Style.NOTCHED_10);
            bar.addPlayer(p);
        }
    }
    public void stopTracking(ServerPlayerEntity p) { if (bar != null) bar.removePlayer(p); }
    public void cleanup() { if (bar != null) bar.clearPlayers(); }

    private static BossBar.Color color(String s) {
        return switch (s) {
            case "red" -> BossBar.Color.RED; case "blue" -> BossBar.Color.BLUE; case "green" -> BossBar.Color.GREEN;
            case "yellow" -> BossBar.Color.YELLOW; case "purple" -> BossBar.Color.PURPLE; default -> BossBar.Color.WHITE;
        };
    }
}
