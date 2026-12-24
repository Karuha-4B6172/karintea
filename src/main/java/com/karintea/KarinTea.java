package com.karintea;

import com.karintea.registry.ModItems;
import com.karintea.registry.ModBlocks;
import net.minecraft.world.item.CreativeModeTabs;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Karin Tea: a small food and farming mod about Huali pears, warm tea and pear pastries.
 */
@Mod(KarinTea.MOD_ID)
public final class KarinTea {
    public static final String MOD_ID = "karintea";
    public static final Logger LOGGER = LoggerFactory.getLogger("Karin Tea");

    public KarinTea(IEventBus modEventBus, ModContainer modContainer) {
        ModBlocks.BLOCKS.register(modEventBus);
        ModItems.ITEMS.register(modEventBus);
        modEventBus.addListener(KarinTea::addCreativeTabItems);
    }

    private static void addCreativeTabItems(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.FOOD_AND_DRINKS) {
            event.accept(ModItems.KARIN_FRUIT);
            event.accept(ModItems.KARIN_TEA);
            event.accept(ModItems.KARIN_PASTRY);
            event.accept(ModItems.KARIN_CORE);
        }
    }
}
