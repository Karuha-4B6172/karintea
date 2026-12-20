package com.karintea.event;

import com.karintea.KarinTea;
import com.karintea.registry.ModItems;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.network.chat.TextColor;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;

/**
 * Adds the two flavour-text lines that turn these ordinary-looking foods into easter eggs.
 */
@EventBusSubscriber(modid = KarinTea.MOD_ID, bus = EventBusSubscriber.Bus.GAME, value = Dist.CLIENT)
public final class ModEvents {
    private static final Style LORE_STYLE = Style.EMPTY
            .withColor(ChatFormatting.GRAY)
            .withItalic(true);
    private static final Style CLUE_STYLE = Style.EMPTY
            .withColor(TextColor.fromRgb(0x8EB9F5))
            .withItalic(true);

    private ModEvents() {
    }

    @SubscribeEvent
    public static void onItemTooltip(ItemTooltipEvent event) {
        ItemStack stack = event.getItemStack();
        if (stack.is(ModItems.KARIN_FRUIT.get())) {
            addClue(event, "tooltip.karintea.karin_fruit.lore", "tooltip.karintea.karin_fruit.clue");
        } else if (stack.is(ModItems.KARIN_TEA.get())) {
            addClue(event, "tooltip.karintea.karin_tea.lore", "tooltip.karintea.karin_tea.clue");
        }
    }

    private static void addClue(ItemTooltipEvent event, String loreKey, String clueKey) {
        event.getToolTip().add(Component.translatable(loreKey).withStyle(LORE_STYLE));
        event.getToolTip().add(Component.translatable(clueKey).withStyle(CLUE_STYLE));
    }
}
