package com.karintea.registry;

import com.karintea.KarinTea;
import com.karintea.block.KarinPearBushBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.neoforged.neoforge.registries.DeferredBlock;
import net.neoforged.neoforge.registries.DeferredRegister;

public final class ModBlocks {
    public static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(KarinTea.MOD_ID);

    /**
     * 花梨丛: planted from 花梨核 on farmland. Right-click a mature bush for 2-3 花梨;
     * the bush resets to age 1 and regrows, so fruit can be farmed renewably.
     */
    public static final DeferredBlock<KarinPearBushBlock> KARIN_PEAR_BUSH = BLOCKS.register("karin_pear_bush",
            () -> new KarinPearBushBlock(BlockBehaviour.Properties.of()
                    .mapColor(MapColor.PLANT)
                    .noCollission()
                    .randomTicks()
                    .instabreak()
                    .sound(SoundType.CROP)
                    .pushReaction(PushReaction.DESTROY)
                    .noOcclusion()));

    private ModBlocks() {
    }
}
