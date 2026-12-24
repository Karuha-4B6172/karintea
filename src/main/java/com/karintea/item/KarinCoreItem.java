package com.karintea.item;

import net.minecraft.world.item.BlockItem;
import net.minecraft.world.level.block.Block;

/**
 * A plantable seed whose item name (花梨核) intentionally differs from its block name (花梨丛).
 */
public final class KarinCoreItem extends BlockItem {
    public KarinCoreItem(Block block, Properties properties) {
        super(block, properties);
    }

    @Override
    public String getDescriptionId() {
        return "item.karintea.karin_core";
    }
}
