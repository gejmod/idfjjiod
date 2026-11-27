package com.forgottenrealms;

import net.fabricmc.api.ModInitializer;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.fabricmc.fabric.api.itemgroup.v1.FabricItemGroup;
import net.fabricmc.fabric.api.object.builder.v1.entity.FabricDefaultAttributeRegistry;
import net.minecraft.component.DataComponentTypes;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.SpawnGroup;
import net.minecraft.entity.attribute.DefaultAttributeContainer;
import net.minecraft.entity.attribute.EntityAttributes;
import net.minecraft.entity.mob.HostileEntity;
import net.minecraft.entity.mob.SpiderEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemGroup;
import net.minecraft.item.ItemStack;
import net.minecraft.item.ToolMaterial;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.registry.tag.BlockTags;
import net.minecraft.registry.tag.ItemTags;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.Rarity;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class ForgottenRealms implements ModInitializer {
    public static final String MOD_ID = "forgottenrealms";
    private static final List<Item> ALL_ITEMS = new ArrayList<>();
    private static final Map<String, Defs.Art> ART_BY_ID = new HashMap<>();

    private static Identifier id(String path) { return Identifier.of(MOD_ID, path); }

    private static Item.Settings settings(String path) {
        return new Item.Settings().registryKey(RegistryKey.of(RegistryKeys.ITEM, id(path)));
    }

    private static Item register(String path, Item item) {
        Registry.register(Registries.ITEM, id(path), item);
        ALL_ITEMS.add(item);
        return item;
    }

    @Override
    public void onInitialize() {
        registerItems();
        registerEntities();
        registerCreativeTab();
        // artifact special effects (on-hit)
        ServerLivingEntityEvents.AFTER_DAMAGE.register((entity, source, baseDamage, damageTaken, blocked) -> {
            if (blocked || damageTaken <= 0) return;
            if (source.getAttacker() instanceof LivingEntity attacker && source.getSource() == attacker) {
                Identifier itemId = Registries.ITEM.getId(attacker.getMainHandStack().getItem());
                if (!itemId.getNamespace().equals(MOD_ID)) return;
                Defs.Art art = ART_BY_ID.get(itemId.getPath());
                if (art != null) Fx.apply(entity, attacker, art.spec(), damageTaken);
            }
        });
    }

    private void registerItems() {
        register("realm_shard", new Item(settings("realm_shard").rarity(Rarity.UNCOMMON)));
        for (String relic : Defs.RELICS) {
            String path = relic + "_relic";
            register(path, new Item(settings(path).rarity(Rarity.EPIC).component(DataComponentTypes.ENCHANTMENT_GLINT_OVERRIDE, true)));
        }
        for (Defs.Art a : Defs.ARTS) {
            ART_BY_ID.put(a.id(), a);
            Rarity rarity = a.rarity().equals("epic") ? Rarity.EPIC : Rarity.RARE;
            ToolMaterial mat = new ToolMaterial(BlockTags.INCORRECT_FOR_NETHERITE_TOOL, a.durability(), 8.0f, 0.0f, 22,
                    ItemTags.NETHERITE_TOOL_MATERIALS);
            float speed = a.hammer() ? -3.0f : -2.4f;
            Item.Settings s = settings(a.id()).rarity(rarity).sword(mat, a.dmg() - 1.0f, speed);
            if (rarity == Rarity.EPIC) s = s.component(DataComponentTypes.ENCHANTMENT_GLINT_OVERRIDE, true);
            register(a.id(), new Item(s));
        }
    }

    @SuppressWarnings("unchecked")
    private void registerEntities() {
        for (Defs.Mob m : Defs.MOBS.values()) {
            RegistryKey<EntityType<?>> key = RegistryKey.of(RegistryKeys.ENTITY_TYPE, id(m.id()));
            DefaultAttributeContainer.Builder attrs;
            EntityType<?> type;
            if (m.kind() == 's') {
                type = EntityType.Builder.create(RealmsSpider::new, SpawnGroup.MONSTER).dimensions(1.4f, 0.9f).maxTrackingRange(10).build(key);
                attrs = SpiderEntity.createSpiderAttributes();
            } else {
                type = EntityType.Builder.create(RealmsMob::new, SpawnGroup.MONSTER).dimensions(0.6f, 1.95f).maxTrackingRange(10).build(key);
                attrs = HostileEntity.createHostileAttributes();
            }
            Registry.register(Registries.ENTITY_TYPE, key, type);
            attrs.add(EntityAttributes.MAX_HEALTH, Math.min(m.hp(), 1000))
                 .add(EntityAttributes.ATTACK_DAMAGE, m.dmg())
                 .add(EntityAttributes.MOVEMENT_SPEED, m.speed())
                 .add(EntityAttributes.FOLLOW_RANGE, m.boss() ? 48 : 32)
                 .add(EntityAttributes.SCALE, m.scale())
                 .add(EntityAttributes.ARMOR, m.boss() ? 8 : 2)
                 .add(EntityAttributes.KNOCKBACK_RESISTANCE, m.boss() ? 0.8 : 0.1);
            FabricDefaultAttributeRegistry.register((EntityType<? extends LivingEntity>) type, attrs);
        }
    }

    private void registerCreativeTab() {
        ItemGroup tab = FabricItemGroup.builder()
                .icon(() -> new ItemStack(Registries.ITEM.get(id("realm_shard"))))
                .displayName(Text.translatable("itemGroup." + MOD_ID))
                .entries((ctx, entries) -> ALL_ITEMS.forEach(entries::add))
                .build();
        Registry.register(Registries.ITEM_GROUP, id("main"), tab);
    }
}
