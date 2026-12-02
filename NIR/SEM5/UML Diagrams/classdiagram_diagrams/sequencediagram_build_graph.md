```plantuml

@startuml
title Классификация дорог и построение дорожного графа

autonumber

actor "Пользователь" as User
participant "MainWindow" as MW
participant "RoadGraphBuilder" as Builder
participant "RoadGraph" as Graph
participant "RoadGraphWindow" as GraphWindow
participant "QGraphicsScene" as Scene

User -> MW: Нажимает «Построить граф»
activate MW

alt classifiedRoads пуст
    MW -> User: Сообщение об отсутствии дорожных данных
else Категории не выбраны
    MW -> User: Сообщение о необходимости выбора категорий
else Данные доступны

    MW -> MW: Фильтрация classifiedRoads\nпо selectedCategories

    alt roadsToBuild пуст
        MW -> User: Дороги выбранных категорий не найдены
    else Найдены подходящие дороги

        create Builder
        MW -> Builder: RoadGraphBuilder()
        activate Builder

        MW -> Builder: build(roadsToBuild)
        Builder -> Builder: nodeLookup.clear()

        loop Для каждой ClassifiedRoad
            Builder -> Builder: processFeature(road)

            Builder -> Builder: Получение геометрии и тегов

            alt Геометрия содержит менее 2 точек
                Builder -> Builder: Пропуск объекта
            else Геометрия корректна

                loop Для каждой пары соседних точек
                    Builder -> Builder: calculateDistance(a, b)

                    alt Длина сегмента меньше 0.01 м
                        Builder -> Builder: Пропуск сегмента
                    else Сегмент корректен

                        Builder -> Builder: getOrCreateNode(a, layer)
                        Builder -> Builder: Поиск существующей вершины

                        alt Вершина не найдена
                            Builder -> Graph: addNode(lat, lon)
                            activate Graph
                            Graph --> Builder: nodeId
                            deactivate Graph
                        else Вершина найдена
                            Builder --> Builder: Существующий nodeId
                        end

                        Builder -> Builder: getOrCreateNode(b, layer)

                        alt Вторая вершина не найдена
                            Builder -> Graph: addNode(lat, lon)
                            activate Graph
                            Graph --> Builder: nodeId
                            deactivate Graph
                        else Вторая вершина найдена
                            Builder --> Builder: Существующий nodeId
                        end

                        alt Дорога с oneWay = -1
                            Builder -> Graph: addEdge(to, from, length)
                        else Обычное направление
                            Builder -> Graph: addEdge(from, to, length)

                            opt Дорога двусторонняя
                                Builder -> Graph: addEdge(to, from, length)
                            end
                        end
                    end
                end
            end
        end

        Builder --> MW: RoadGraph
        deactivate Builder

        MW -> MW: Сохранение результата в roadGraph

        create GraphWindow
        MW -> GraphWindow: RoadGraphWindow(roadGraph)
        activate GraphWindow

        GraphWindow -> GraphWindow: Создание QGraphicsScene
        GraphWindow -> GraphWindow: Создание QGraphicsView

        GraphWindow -> GraphWindow: drawGraph(graph)
        GraphWindow -> Scene: clear()

        loop Для каждого ребра
            GraphWindow -> Scene: addLine()
        end

        loop Для каждой вершины
            opt Конец дороги или перекрёсток
                GraphWindow -> Scene: addEllipse()
            end
        end

        GraphWindow -> GraphWindow: fitInView()
        GraphWindow --> MW: Окно построено
        MW -> GraphWindow: show()

        deactivate GraphWindow

        MW --> User: Отображение построенного графа
    end
end

deactivate MW
@enduml

```