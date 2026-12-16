```plantuml

@startuml

skinparam backgroundColor white
skinparam componentStyle rectangle
skinparam shadowing false
skinparam defaultFontName Arial
skinparam ArrowColor #49657E
skinparam component {
    BackgroundColor #EAF2F8
    BorderColor #49657E
    FontColor #1F2933
}

component "Загрузка и обработка\nгеоданных" as Data
component "Модель сцены и\nпреобразование координат" as Scene
component "Построение и визуализация\n3D-модели" as Visualization
component "Анализ дорожной сети" as Roads
component "Пользовательский интерфейс\nи управление системой" as UI
component "Сохранение модели" as Serializer

UI -down-> Data : Загрузка данных
Data -down-> Scene : Геопространственные данные
Scene -down-> Visualization : Данные сцены
Data --> Roads : Дорожные объекты
Scene -[hidden]right-> Roads

Scene -[hidden]down->Visualization
Visualization -up-> UI : Управление отображением
Roads -up-> UI : Графы дорог

Roads -down-> Serializer
Scene -down-> Serializer

@enduml


```