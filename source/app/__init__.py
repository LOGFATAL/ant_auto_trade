from .app import AntAutoTrade

class App(AntAutoTrade):
    
    def __init__(self) -> None:
        super().__init__()
        
    def Launch(self) -> None:
        self.Init()
        self.Setup()
        self.FetchData()
        
        self.Run()