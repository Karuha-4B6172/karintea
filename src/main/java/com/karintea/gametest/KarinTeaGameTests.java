package com.karintea.gametest;

import com.karintea.KarinTea;
import com.karintea.block.KarinPearBushBlock;
import com.karintea.registry.ModBlocks;
import com.karintea.registry.ModItems;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.tags.ItemTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodProperties;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.Rarity;
import net.minecraft.world.item.UseAnim;
import net.minecraft.world.item.crafting.CraftingInput;
import net.minecraft.world.item.crafting.CraftingRecipe;
import net.minecraft.world.item.crafting.RecipeHolder;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import net.neoforged.neoforge.common.Tags;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Optional;

/**
 * Runtime checks run by {@code gradlew runGameTestServer}. These are excluded from the release jar.
 */
@GameTestHolder(KarinTea.MOD_ID)
@PrefixGameTestTemplate(false)
@SuppressWarnings("removal")
public final class KarinTeaGameTests {
    private KarinTeaGameTests() {
    }

    @GameTest(template = "empty", timeoutTicks = 200)
    public static void itemsAreRegisteredWithIntendedProperties(GameTestHelper helper) {
        Item fruit = ModItems.KARIN_FRUIT.get();
        Item tea = ModItems.KARIN_TEA.get();

        helper.assertValueEqual(BuiltInRegistries.ITEM.getKey(fruit).toString(), "karintea:karin_fruit",
                "花梨 must be registered under karintea:karin_fruit");
        helper.assertValueEqual(BuiltInRegistries.ITEM.getKey(tea).toString(), "karintea:karin_tea",
                "花梨茶 must be registered under karintea:karin_tea");

        ItemStack fruitStack = new ItemStack(fruit);
        FoodProperties fruitFood = fruitStack.getFoodProperties(null);
        helper.assertTrue(fruitFood != null, "花梨 must be a food item");
        helper.assertValueEqual(fruitFood.nutrition(), 5, "花梨 restores 5 hunger");
        helper.assertTrue(Math.abs(fruitFood.saturation() - 6.0F) < 0.001F,
                "花梨 restores 6 saturation (5 nutrition * 0.6 modifier * 2)");
        helper.assertValueEqual(fruitStack.getRarity(), Rarity.UNCOMMON, "花梨 has uncommon rarity");
        helper.assertTrue(fruitStack.is(ItemTags.FOX_FOOD), "花梨 is valid fox food");
        helper.assertTrue(fruitStack.is(Tags.Items.FOODS_FRUIT), "花梨 belongs to the common c:foods/fruit tag");
        helper.assertTrue(fruitStack.is(Tags.Items.FOODS), "花梨 belongs to the common c:foods tag");

        ItemStack teaStack = new ItemStack(tea);
        FoodProperties teaFood = teaStack.getFoodProperties(null);
        helper.assertTrue(teaFood != null, "花梨茶 must be a food/drink item");
        helper.assertValueEqual(teaFood.nutrition(), 3, "花梨茶 restores 3 hunger");
        helper.assertTrue(Math.abs(teaFood.saturation() - 3.0F) < 0.001F,
                "花梨茶 restores 3 saturation (3 nutrition * 0.5 modifier * 2)");
        helper.assertTrue(teaFood.canAlwaysEat(), "花梨茶 can be drunk even when the hunger bar is full");
        helper.assertValueEqual(teaStack.getMaxStackSize(), 16, "花梨茶 stacks to 16");
        helper.assertValueEqual(tea.getUseAnimation(teaStack), UseAnim.DRINK,
                "花梨茶 uses the drinking animation");
        helper.assertValueEqual(teaStack.getRarity(), Rarity.RARE, "花梨茶 has rare rarity");
        helper.assertTrue(teaFood.usingConvertsTo().isPresent()
                        && teaFood.usingConvertsTo().get().is(Items.GLASS_BOTTLE),
                "Drinking 花梨茶 converts the bottle back into a glass bottle");
        helper.assertTrue(teaStack.getCraftingRemainingItem().is(Items.GLASS_BOTTLE),
                "花梨茶 has a glass-bottle crafting remainder");
        helper.assertTrue(teaStack.is(Tags.Items.FOODS), "花梨茶 belongs to the common c:foods tag");

        ItemStack pastryStack = new ItemStack(ModItems.KARIN_PASTRY.get());
        FoodProperties pastryFood = pastryStack.getFoodProperties(null);
        helper.assertTrue(pastryFood != null, "花梨酥 must be a food item");
        helper.assertValueEqual(pastryFood.nutrition(), 6, "花梨酥 restores 6 hunger");
        helper.assertTrue(Math.abs(pastryFood.saturation() - 8.4F) < 0.001F,
                "花梨酥 restores 8.4 saturation (6 nutrition * 0.7 modifier * 2)");
        helper.assertValueEqual(pastryFood.eatDurationTicks(), 16, "花梨酥 is a fast snack (0.8 seconds)");
        helper.assertTrue(pastryStack.is(Tags.Items.FOODS_COOKIE), "花梨酥 belongs to the common cookie food tag");
        helper.assertTrue(pastryStack.is(Tags.Items.FOODS), "花梨酥 belongs to the common c:foods tag");

        ItemStack coreStack = new ItemStack(ModItems.KARIN_CORE.get());
        helper.assertValueEqual(coreStack.getDescriptionId(), "item.karintea.karin_core",
                "花梨核 uses its own item translation key");
        helper.assertTrue(coreStack.getItem() instanceof BlockItem blockItem
                        && blockItem.getBlock() == ModBlocks.KARIN_PEAR_BUSH.get(),
                "花梨核 places the 花梨丛 block");
        helper.assertValueEqual(BuiltInRegistries.BLOCK.getKey(ModBlocks.KARIN_PEAR_BUSH.get()).toString(),
                "karintea:karin_pear_bush", "花梨丛 must be registered under karintea:karin_pear_bush");
        helper.assertValueEqual(ModBlocks.KARIN_PEAR_BUSH.get().defaultBlockState().getValue(KarinPearBushBlock.AGE), 0,
                "花梨丛 starts at age 0");
        helper.succeed();
    }

    @GameTest(template = "empty", timeoutTicks = 200)
    public static void fruitRecipeCraftsTwoAtAnyGridOffset(GameTestHelper helper) {
        ItemStack sugar = new ItemStack(Items.SUGAR);
        ItemStack apple = new ItemStack(Items.APPLE);
        ItemStack berries = new ItemStack(Items.SWEET_BERRIES);
        ItemStack petals = new ItemStack(Items.PINK_PETALS);

        // Top-left placement in a 3x3 grid.
        List<ItemStack> topLeft = emptyGrid();
        topLeft.set(0, sugar.copy());
        topLeft.set(1, apple.copy());
        topLeft.set(3, berries.copy());
        topLeft.set(4, petals.copy());
        assertCrafts(helper, topLeft, ModItems.KARIN_FRUIT.get(), 2, "karintea:karin_fruit");

        // The same 2x2 block shifted to the bottom-right proves the shaped recipe is not pinned to (0,0).
        List<ItemStack> bottomRight = emptyGrid();
        bottomRight.set(4, sugar.copy());
        bottomRight.set(5, apple.copy());
        bottomRight.set(7, berries.copy());
        bottomRight.set(8, petals.copy());
        assertCrafts(helper, bottomRight, ModItems.KARIN_FRUIT.get(), 2, "karintea:karin_fruit");
        helper.succeed();
    }

    @GameTest(template = "empty", timeoutTicks = 200)
    public static void teaRecipeIsShapeless(GameTestHelper helper) {
        List<ItemStack> firstOrder = emptyGrid();
        firstOrder.set(0, new ItemStack(ModItems.KARIN_FRUIT.get()));
        firstOrder.set(4, new ItemStack(Items.GLASS_BOTTLE));
        firstOrder.set(8, new ItemStack(Items.SUGAR));
        assertCrafts(helper, firstOrder, ModItems.KARIN_TEA.get(), 1, "karintea:karin_tea");

        List<ItemStack> secondOrder = emptyGrid();
        secondOrder.set(1, new ItemStack(Items.SUGAR));
        secondOrder.set(5, new ItemStack(ModItems.KARIN_FRUIT.get()));
        secondOrder.set(6, new ItemStack(Items.GLASS_BOTTLE));
        assertCrafts(helper, secondOrder, ModItems.KARIN_TEA.get(), 1, "karintea:karin_tea");
        helper.succeed();
    }

    @GameTest(template = "empty", timeoutTicks = 200)
    public static void coreAndPastryRecipesAreShapeless(GameTestHelper helper) {
        List<ItemStack> coreInput = emptyGrid();
        coreInput.set(4, new ItemStack(ModItems.KARIN_FRUIT.get()));
        assertCrafts(helper, coreInput, ModItems.KARIN_CORE.get(), 1, "karintea:karin_core");

        List<ItemStack> pastryInput = emptyGrid();
        pastryInput.set(0, new ItemStack(ModItems.KARIN_FRUIT.get()));
        pastryInput.set(4, new ItemStack(Items.SUGAR));
        pastryInput.set(8, new ItemStack(Items.WHEAT));
        assertCrafts(helper, pastryInput, ModItems.KARIN_PASTRY.get(), 2, "karintea:karin_pastry");

        List<ItemStack> pastryInputReordered = emptyGrid();
        pastryInputReordered.set(2, new ItemStack(Items.WHEAT));
        pastryInputReordered.set(5, new ItemStack(ModItems.KARIN_FRUIT.get()));
        pastryInputReordered.set(6, new ItemStack(Items.SUGAR));
        assertCrafts(helper, pastryInputReordered, ModItems.KARIN_PASTRY.get(), 2, "karintea:karin_pastry");
        helper.succeed();
    }

    @GameTest(template = "empty", timeoutTicks = 200)
    public static void foodsCanBeEatenAndTeaReturnsABottle(GameTestHelper helper) {
        Player player = helper.makeMockPlayer(GameType.SURVIVAL);

        player.getFoodData().setFoodLevel(8);
        player.getFoodData().setSaturation(0.0F);
        ItemStack fruitStack = new ItemStack(ModItems.KARIN_FRUIT.get(), 2);
        player.setItemInHand(InteractionHand.MAIN_HAND, fruitStack);
        ItemStack fruitAfterEating = fruitStack.finishUsingItem(helper.getLevel(), player);
        helper.assertValueEqual(player.getFoodData().getFoodLevel(), 13,
                "Eating 花梨 should restore 5 hunger");
        helper.assertValueEqual(fruitAfterEating.getCount(), 1,
                "Eating one 花梨 should leave the second one in the stack");
        helper.assertTrue(fruitAfterEating.is(ModItems.KARIN_FRUIT.get()),
                "The remaining stack must still be 花梨");

        // Full hunger bar: 花梨茶 is always edible and must hand the empty bottle back.
        player.getFoodData().setFoodLevel(20);
        player.getFoodData().setSaturation(0.0F);
        ItemStack teaStack = new ItemStack(ModItems.KARIN_TEA.get());
        player.setItemInHand(InteractionHand.MAIN_HAND, teaStack);
        ItemStack teaAfterDrinking = teaStack.finishUsingItem(helper.getLevel(), player);
        helper.assertTrue(teaStack.isEmpty(), "The 花梨茶 stack should be consumed");
        helper.assertTrue(teaAfterDrinking.is(Items.GLASS_BOTTLE),
                "Drinking 花梨茶 should return a glass bottle");
        helper.assertValueEqual(teaAfterDrinking.getCount(), 1, "Exactly one glass bottle is returned");
        helper.assertValueEqual(player.getFoodData().getFoodLevel(), 20,
                "Drinking at full hunger must not push hunger above 20");
        helper.assertTrue(player.getFoodData().getSaturationLevel() > 0.0F,
                "花梨茶 should still restore saturation when drunk at full hunger");
        helper.succeed();
    }

    @GameTest(template = "empty", timeoutTicks = 200)
    public static void teaGrantsRegenerationAndSpeed(GameTestHelper helper) {
        Player player = helper.makeMockPlayer(GameType.SURVIVAL);
        player.getFoodData().setFoodLevel(10);
        player.getFoodData().setSaturation(0.0F);
        ItemStack teaStack = new ItemStack(ModItems.KARIN_TEA.get());
        player.setItemInHand(InteractionHand.MAIN_HAND, teaStack);
        teaStack.finishUsingItem(helper.getLevel(), player);

        MobEffectInstance regeneration = player.getEffect(MobEffects.REGENERATION);
        MobEffectInstance speed = player.getEffect(MobEffects.MOVEMENT_SPEED);
        helper.assertTrue(regeneration != null, "花梨茶 must grant Regeneration");
        helper.assertTrue(regeneration.getDuration() >= 100, "Regeneration lasts about 6 seconds");
        helper.assertValueEqual(regeneration.getAmplifier(), 0, "Regeneration is level I");
        helper.assertTrue(speed != null, "花梨茶 must grant Speed");
        helper.assertTrue(speed.getDuration() >= 500, "Speed lasts about 30 seconds");
        helper.assertValueEqual(speed.getAmplifier(), 0, "Speed is level I");
        helper.succeed();
    }

    @GameTest(template = "empty", timeoutTicks = 200)
    public static void pearBushGrowsWithBonemealAndHarvestsFruit(GameTestHelper helper) {
        BlockPos farmland = new BlockPos(0, 0, 0);
        BlockPos bushPos = new BlockPos(0, 1, 0);
        KarinPearBushBlock bush = ModBlocks.KARIN_PEAR_BUSH.get();
        helper.setBlock(farmland, Blocks.FARMLAND.defaultBlockState());
        helper.setBlock(bushPos, bush.defaultBlockState());

        BlockState young = helper.getBlockState(bushPos);
        helper.assertTrue(bush.isValidBonemealTarget(helper.getLevel(), helper.absolutePos(bushPos), young),
                "A young 花梨丛 accepts bone meal");
        bush.performBonemeal(helper.getLevel(), helper.getLevel().random, helper.absolutePos(bushPos), young);
        helper.assertValueEqual(helper.getBlockState(bushPos).getValue(KarinPearBushBlock.AGE), 1,
                "Bone meal advances 花梨丛 by one age");

        BlockState mature = bush.defaultBlockState().setValue(KarinPearBushBlock.AGE, KarinPearBushBlock.MAX_AGE);
        helper.setBlock(bushPos, mature);
        helper.assertFalse(bush.isValidBonemealTarget(helper.getLevel(), helper.absolutePos(bushPos), mature),
                "A mature 花梨丛 does not accept more bone meal");

        Player player = helper.makeMockPlayer(GameType.SURVIVAL);
        helper.useBlock(bushPos, player);
        helper.assertValueEqual(helper.getBlockState(bushPos).getValue(KarinPearBushBlock.AGE), 1,
                "Harvesting resets 花梨丛 to age 1 so it can regrow");
        helper.assertItemEntityPresent(ModItems.KARIN_FRUIT.get(), bushPos, 2.0);
        helper.succeed();
    }

    @GameTest(template = "empty", timeoutTicks = 200)
    public static void visibleAdvancementTreeLoads(GameTestHelper helper) {
        for (String path : List.of("root", "first_pear", "brew_tea", "pastry", "tea_party")) {
            ResourceLocation id = ResourceLocation.fromNamespaceAndPath(KarinTea.MOD_ID, path);
            helper.assertTrue(helper.getLevel().getServer().getAdvancements().get(id) != null,
                    "Advancement " + id + " must load");
        }
        helper.succeed();
    }

    @GameTest(template = "empty", timeoutTicks = 200)
    public static void teaPartyAdvancementNeedsBothItems(GameTestHelper helper) {
        ServerPlayer player = helper.makeMockServerPlayerInLevel();
        player.getAbilities().instabuild = false;
        player.getFoodData().setFoodLevel(8);
        player.getFoodData().setSaturation(0.0F);

        ItemStack fruitStack = new ItemStack(ModItems.KARIN_FRUIT.get());
        player.setItemInHand(InteractionHand.MAIN_HAND, fruitStack);
        fruitStack.finishUsingItem(helper.getLevel(), player);

        ResourceLocation id = ResourceLocation.fromNamespaceAndPath(KarinTea.MOD_ID, "tea_party");
        var advancement = helper.getLevel().getServer().getAdvancements().get(id);
        helper.assertTrue(advancement != null, "The tea_party advancement must load");
        helper.assertFalse(player.getAdvancements().getOrStartProgress(advancement).isDone(),
                "Eating only 花梨 must not complete the tea party");

        ItemStack teaStack = new ItemStack(ModItems.KARIN_TEA.get());
        player.setItemInHand(InteractionHand.MAIN_HAND, teaStack);
        teaStack.finishUsingItem(helper.getLevel(), player);
        helper.assertTrue(player.getAdvancements().getOrStartProgress(advancement).isDone(),
                "Eating 花梨 and drinking 花梨茶 in the same adventure must complete the tea party advancement");
        helper.succeed();
    }

    private static List<ItemStack> emptyGrid() {
        return new ArrayList<>(Collections.nCopies(9, ItemStack.EMPTY));
    }

    private static void assertCrafts(
            GameTestHelper helper,
            List<ItemStack> slots,
            Item expectedItem,
            int expectedCount,
            String expectedRecipeId
    ) {
        CraftingInput input = CraftingInput.of(3, 3, slots);
        Optional<RecipeHolder<CraftingRecipe>> found = helper.getLevel().getRecipeManager()
                .getRecipeFor(RecipeType.CRAFTING, input, helper.getLevel());
        helper.assertTrue(found.isPresent(), "Expected a crafting recipe for " + expectedRecipeId);
        helper.assertValueEqual(found.get().id().toString(), expectedRecipeId,
                "Unexpected recipe matched the test ingredients");
        ItemStack result = found.get().value().assemble(input, helper.getLevel().registryAccess());
        helper.assertTrue(result.is(expectedItem),
                "Recipe " + expectedRecipeId + " returned " + result + " instead of " + expectedItem);
        helper.assertValueEqual(result.getCount(), expectedCount,
                "Recipe " + expectedRecipeId + " returned the wrong count");
    }
}
