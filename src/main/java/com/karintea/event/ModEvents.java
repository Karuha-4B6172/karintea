package com.karintea.event;

import com.karintea.KarinTea;
import com.karintea.registry.ModItems;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.world.item.ItemStack;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.ItemTooltipEvent;

/**
 * Adds a compact gameplay tooltip for the two effects granted by 花梨茶.
 */
@EventBusSubscriber(modid = KarinTea.MOD_ID, bus = EventBusSubscriber.Bus.GAME, value = Dist.CLIENT)
public final class ModEvents {
    private static final Style EFFECT_STYLE = Style.EMPTY
            .withColor(ChatFormatting.GRAY)
            .withItalic(true);

    private ModEvents() {
    }

    @SubscribeEvent
    public static void onItemTooltip(ItemTooltipEvent event) {
        ItemStack stack = event.getItemStack();
        if (stack.is(ModItems.KARIN_TEA.get())) {
            event.getToolTip().add(Component.translatable("tooltip.karintea.karin_tea.effects").withStyle(EFFECT_STYLE));
        }
    }
}
