package com.forgottenrealms.client;

import com.forgottenrealms.Defs;
import com.forgottenrealms.ForgottenRealms;
import com.forgottenrealms.RealmsMob;
import com.forgottenrealms.RealmsSpider;
import net.fabricmc.api.ClientModInitializer;
import net.fabricmc.fabric.api.client.rendering.v1.EntityRendererRegistry;
import net.minecraft.entity.EntityType;
import net.minecraft.registry.Registries;
import net.minecraft.util.Identifier;

public class ForgottenRealmsClient implements ClientModInitializer {
    @Override
    @SuppressWarnings("unchecked")
    public void onInitializeClient() {
        for (Defs.Mob m : Defs.MOBS.values()) {
            Identifier tex = Identifier.of(ForgottenRealms.MOD_ID, "textures/entity/" + m.id() + ".png");
            EntityType<?> type = Registries.ENTITY_TYPE.get(Identifier.of(ForgottenRealms.MOD_ID, m.id()));
            if (m.kind() == 's') {
                EntityRendererRegistry.register((EntityType<RealmsSpider>) type, ctx -> new RealmsSpiderRenderer(ctx, tex));
            } else {
                EntityRendererRegistry.register((EntityType<RealmsMob>) type, ctx -> new RealmsBipedRenderer(ctx, tex));
            }
        }
    }
}
