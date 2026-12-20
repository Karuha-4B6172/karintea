package com.karintea.registry;

import com.karintea.KarinTea;
import com.karintea.item.KarinTeaItem;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModItems {
    public static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(KarinTea.MOD_ID);

    /**
     * 花梨: a sweet, flower-scented pear. It restores 5 hunger and 6 saturation.
     */
    public static final DeferredItem<Item> KARIN_FRUIT = ITEMS.register("karin_fruit",
            () -> new Item(new Item.Properties()
                    .food(new FoodProperties.Builder()
                            .nutrition(5)
                            .saturationModifier(0.6F)
                            .build())
                    .rarity(Rarity.UNCOMMON)));

    /**
     * 花梨茶: an always-edible drink. It stacks to 16 and gives the glass bottle back.
     * It restores 3 hunger and 3 saturation.
     */
    public static final DeferredItem<KarinTeaItem> KARIN_TEA = ITEMS.register("karin_tea",
            () -> new KarinTeaItem(new Item.Properties()
                    .stacksTo(16)
                    .craftRemainder(Items.GLASS_BOTTLE)
                    .food(new FoodProperties.Builder()
                            .nutrition(3)
                            .saturationModifier(0.5F)
                            .alwaysEdible()
                            .usingConvertsTo(Items.GLASS_BOTTLE)
                            .build())
                    .rarity(Rarity.RARE)));

    private ModItems() {
    }
}
