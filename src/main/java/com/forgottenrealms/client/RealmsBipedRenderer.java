package com.forgottenrealms.client;

import com.forgottenrealms.RealmsMob;
import net.minecraft.client.render.entity.BipedEntityRenderer;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.model.BipedEntityModel;
import net.minecraft.client.render.entity.model.EntityModelLayers;
import net.minecraft.client.render.entity.state.BipedEntityRenderState;
import net.minecraft.util.Identifier;

public class RealmsBipedRenderer extends BipedEntityRenderer<RealmsMob, BipedEntityRenderState, BipedEntityModel<BipedEntityRenderState>> {
    private final Identifier texture;

    public RealmsBipedRenderer(EntityRendererFactory.Context ctx, Identifier texture) {
        super(ctx, new BipedEntityModel<>(ctx.getPart(EntityModelLayers.ZOMBIE)), 0.5f);
        this.texture = texture;
    }

    @Override public BipedEntityRenderState createRenderState() { return new BipedEntityRenderState(); }
    @Override public Identifier getTexture(BipedEntityRenderState state) { return texture; }
}
