
#pragma once

#include "demreader.hpp"
#include "osmfeature.hpp"

#include <QVector>
struct SceneData {
  DEMData dem;
  QVector<OSMFeature> features;

  void clear() {
    dem = DEMData{};
    features.clear();
  }

  bool hasDEM() const { return dem.width >= 2 && dem.height >= 2; }

  bool hasFeatures() const { return !features.isEmpty(); }
};
