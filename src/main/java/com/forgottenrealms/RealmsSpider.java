package com.forgottenrealms;

import net.minecraft.entity.Entity;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.mob.SpiderEntity;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.world.World;

/** Spider-type mob (wall climbing, pounce) with the same ability system as RealmsMob. */
public class RealmsSpider extends SpiderEntity {
    private final MobLogic logic;

    public RealmsSpider(EntityType<? extends RealmsSpider> type, World world) {
        super(type, world);
        this.logic = new MobLogic(this);
    }

    @Override public void tick() { super.tick(); logic.tick(); }

    @Override
    public boolean tryAttack(ServerWorld world, Entity target) {
        boolean r = super.tryAttack(world, target);
        if (r) logic.onHit(target);
        return r;
    }

    @Override public boolean canImmediatelyDespawn(double distanceSquared) { return false; }
    @Override public void onStartedTrackingBy(ServerPlayerEntity p) { super.onStartedTrackingBy(p); logic.startTracking(p); }
    @Override public void onStoppedTrackingBy(ServerPlayerEntity p) { super.onStoppedTrackingBy(p); logic.stopTracking(p); }
    @Override public void remove(RemovalReason reason) { logic.cleanup(); super.remove(reason); }
}
