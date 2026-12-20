package com.karintea;

import com.karintea.registry.ModItems;
import net.minecraft.world.item.CreativeModeTabs;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.neoforge.event.BuildCreativeModeTabContentsEvent;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

/**
 * Karin Tea: a tiny, unofficial easter-egg mod about a pear and a warm cup of tea.
 */
@Mod(KarinTea.MOD_ID)
public final class KarinTea {
    public static final String MOD_ID = "karintea";
    public static final Logger LOGGER = LoggerFactory.getLogger("Karin Tea");

    public KarinTea(IEventBus modEventBus, ModContainer modContainer) {
        ModItems.ITEMS.register(modEventBus);
        modEventBus.addListener(KarinTea::addCreativeTabItems);
    }

    private static void addCreativeTabItems(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.FOOD_AND_DRINKS) {
            event.accept(ModItems.KARIN_FRUIT);
            event.accept(ModItems.KARIN_TEA);
        }
    }
}
