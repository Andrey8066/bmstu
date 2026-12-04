
#pragma once

#include "osmfeature.hpp"

#include <QJsonArray>
#include <QString>
#include <QVector>

class OSMDataParser {
public:
  static QVector<OSMFeature> parse(const QJsonArray &elements);

  static bool loadFile(const QString &fileName, QVector<OSMFeature> &out,
                       QString *error = nullptr);
};
