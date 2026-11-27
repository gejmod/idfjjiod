package com.forgottenrealms.client;

import com.forgottenrealms.RealmsSpider;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.client.render.entity.model.EntityModelLayers;
import net.minecraft.client.render.entity.model.SpiderEntityModel;
import net.minecraft.client.render.entity.state.LivingEntityRenderState;
import net.minecraft.util.Identifier;

public class RealmsSpiderRenderer extends MobEntityRenderer<RealmsSpider, LivingEntityRenderState, SpiderEntityModel> {
    private final Identifier texture;

    public RealmsSpiderRenderer(EntityRendererFactory.Context ctx, Identifier texture) {
        super(ctx, new SpiderEntityModel(ctx.getPart(EntityModelLayers.SPIDER)), 1.0f);
        this.texture = texture;
    }

    @Override public LivingEntityRenderState createRenderState() { return new LivingEntityRenderState(); }
    @Override public Identifier getTexture(LivingEntityRenderState state) { return texture; }
}
