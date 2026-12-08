from Foundation.MonetizationManager import MonetizationManager
from HOPA.Entities.StorePage.Buttons.ButtonMixin import ButtonMixin
from Foundation.Systems.SystemMonetization import SystemMonetization


class ButtonPurchase(ButtonMixin):
    aliases = {
        "price": "$AliasStoreButtonPrice",
        "title": "$AliasStoreButtonTitle",
        "descr": "$AliasStoreButtonDescr",
        "energy": "$AliasStoreEnergyReward",
        "gold": "$AliasStoreGoldReward",
        "discount": "$AliasStoreButtonDiscount",
    }
    action = "purchase"

    def __init__(self, params, button_movie, icon_movie):
        self._blocked = button_movie.getParam("Block")
        super(ButtonPurchase, self).__init__(params, button_movie, icon_movie)

    # Texts

    def _getAliasAndTextID(self):
        alias_param = {
            self.aliases["price"]: self.params.price_text_id,
            self.aliases["title"]: self.params.title_text_id,
            self.aliases["descr"]: self.params.descr_text_id,
            self.aliases["gold"]: self.params.gold_reward_text_id,
            self.aliases["energy"]: self.params.energy_reward_text_id,
            self.aliases["discount"]: self.params.discount_text_id,
        }
        if SystemMonetization.isPurchaseDelayed(self.product_params.id):
            alias_param[self.aliases["price"]] = self.params.restore_text_id

        return alias_param

    def setText(self):
        # StoreManager guarantees that product exists
        product = self.product_params

        price_text_id = self._getTextID("price")
        Mengine.setTextAlias(self.env, self.aliases["price"], price_text_id)
        if "%s" in Mengine.getTextFromId(price_text_id):
            price_text = product.formatted_price or MonetizationManager.PRICE_UNAVAILABLE
            self.setTextArguments("price", price_text)
        else:
            Mengine.removeTextAliasArguments(self.env, self.aliases["price"])

        reward = product.reward
        self.setTextArguments("gold", reward.get("Gold", 0))
        self.setTextArguments("energy", reward.get("Energy", 0))

        discount_text_id = self.params.discount_text_id
        discount_text = Mengine.getTextFromId(discount_text_id)
        if "%s" in discount_text:
            discount_alias = self.aliases["discount"]
            if "%%" in discount_text and product.discount is not None:
                Mengine.setTextAlias(self.env, discount_alias, discount_text_id)
                self.setTextArguments("discount", product.discount)
            else:
                Mengine.removeTextAliasArguments(self.env, discount_alias)
                Mengine.setTextAlias(self.env, discount_alias, "ID_EMPTY")

        self.setBlock(self._blocked)

    def setBlock(self, state):
        self._blocked = state
        product = self.product_params
        price_unavailable = not product.formatted_price and SystemMonetization.isPurchaseDelayed(product.id) is False
        super(ButtonPurchase, self).setBlock(state or price_unavailable)

    def _prepare(self):
        self._submovies = ["BonusTag", self.params.discount_submovie]

        if self.hasSubmovie(self.params.discount_submovie) is True:
            self.setEnableSubmovie(self.params.discount_submovie, self.product_params.discount is not None)

    # Scopes

    def _scopeAction(self, source):
        # check for delayed, then use PaymentProvider for payment
        source.addFunction(SystemMonetization.pay, self.params.product_id)
