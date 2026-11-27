package com.forgottenrealms;

import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.registry.Registries;
import net.minecraft.util.Identifier;

/** Applies effect specs such as "minecraft:wither:5:1;fire:6;steal:0.3;self:minecraft:speed:6:1". */
public final class Fx {
    private Fx() {}

    public static void apply(LivingEntity target, LivingEntity self, String specs, float dealt) {
        if (specs == null) return;
        for (String raw : specs.split(";")) {
            String s = raw.trim();
            if (s.isEmpty()) continue;
            if (s.startsWith("fire:")) {
                target.setOnFireFor(Integer.parseInt(s.substring(5)));
            } else if (s.startsWith("freeze:")) {
                target.setFrozenTicks(Integer.parseInt(s.substring(7)) * 20);
            } else if (s.startsWith("steal:")) {
                if (self != null) self.heal(dealt * Float.parseFloat(s.substring(6)));
            } else {
                LivingEntity who = target;
                if (s.startsWith("self:")) { who = self; s = s.substring(5); }
                if (who == null) continue;
                String[] p = s.split(":"); // namespace:id:seconds:amplifier
                final LivingEntity fwho = who;
                final int ticks = Integer.parseInt(p[2]) * 20, amp = Integer.parseInt(p[3]);
                Registries.STATUS_EFFECT.getEntry(Identifier.of(p[0], p[1]))
                        .ifPresent(e -> fwho.addStatusEffect(new StatusEffectInstance(e, ticks, amp)));
            }
        }
    }
}
