package com.forgottenrealms;

import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.ai.goal.*;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.world.World;

/** Biped / flying mob. Stats, abilities and boss behaviour come from {@link Defs}. */
public class RealmsMob extends HostileEntity {
    private final MobLogic logic;

    public RealmsMob(EntityType<? extends RealmsMob> type, World world) {
        super(type, world);
        this.logic = new MobLogic(this);
    }

    @Override
    protected void initGoals() {
        goalSelector.add(0, new SwimGoal(this));
        goalSelector.add(2, new MeleeAttackGoal(this, 1.0, false));
        goalSelector.add(5, new WanderAroundFarGoal(this, 0.8));
        goalSelector.add(6, new LookAtEntityGoal(this, PlayerEntity.class, 10.0f));
        goalSelector.add(7, new LookAroundGoal(this));
        targetSelector.add(1, new RevengeGoal(this));
        targetSelector.add(2, new ActiveTargetGoal<>(this, PlayerEntity.class, true));
    }

    @Override public void tick() { super.tick(); logic.tick(); }

    @Override
    public boolean tryAttack(ServerWorld world, Entity target) {
        boolean r = super.tryAttack(world, target);
        if (r) logic.onHit(target);
        return r;
    }

    @Override public boolean canBreatheInWater() { return true; }
    @Override public boolean canImmediatelyDespawn(double distanceSquared) { return false; }
    @Override public void onStartedTrackingBy(ServerPlayerEntity p) { super.onStartedTrackingBy(p); logic.startTracking(p); }
    @Override public void onStoppedTrackingBy(ServerPlayerEntity p) { super.onStoppedTrackingBy(p); logic.stopTracking(p); }
    @Override public void remove(RemovalReason reason) { logic.cleanup(); super.remove(reason); }
}
