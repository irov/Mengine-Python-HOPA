from HOPA.Macro.MacroCommand import MacroCommand


class MacroGameComplete(MacroCommand):
    def _onValues(self, values):
        pass

    def _onInitialize(self):
        pass

    def _onGenerate(self, source):
        # source.addTask("TaskFunction", Fn = Mengine.changeCurrentAccountSettingUInt, Args = ("IsBonusChapter", 2))
        source.addFunction(Mengine.changeCurrentAccountSettingBool, "GameComplete", True)
        source.addNotify(Notificator.onGameComplete)
        pass

    pass
