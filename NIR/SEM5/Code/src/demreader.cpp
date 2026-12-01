
#include "demreader.hpp"

#include <gdal_priv.h>

#include <algorithm>
#include <cmath>
#include <limits>
#include <vector>

#include <QDebug>

namespace {

// Gaussian Blur с разделимым ядром.
// sigma задаётся в пикселях DEM.
void smoothElevation(std::vector<float> &elevation, int width, int height,
                     float sigma) {
  if (sigma <= 0.001f || width < 2 || height < 2)
    return;

  const int radius = static_cast<int>(std::ceil(3.0f * sigma));

  const float sigmaSquared = sigma * sigma;

  std::vector<float> kernel(radius * 2 + 1);

  for (int i = -radius; i <= radius; ++i) {
    kernel[i + radius] = std::exp(-(i * i) / (2.0f * sigmaSquared));
  }

  const std::size_t size = static_cast<std::size_t>(width) * height;

  std::vector<float> horizontal(size);
  std::vector<float> smoothed(size);

  // Горизонтальный проход.
  for (int y = 0; y < height; ++y) {
    for (int x = 0; x < width; ++x) {
      const std::size_t index = static_cast<std::size_t>(y) * width + x;

      const float center = elevation[index];

      if (!std::isfinite(center)) {
        horizontal[index] = center;
        continue;
      }

      float weightedSum = 0.0f;
      float weightSum = 0.0f;

      for (int k = -radius; k <= radius; ++k) {
        const int nx = x + k;

        if (nx < 0 || nx >= width)
          continue;

        const float value = elevation[static_cast<std::size_t>(y) * width + nx];

        if (!std::isfinite(value))
          continue;

        const float weight = kernel[k + radius];

        weightedSum += value * weight;
        weightSum += weight;
      }

      horizontal[index] = weightSum > 0.0f ? weightedSum / weightSum : center;
    }
  }

  // Вертикальный проход.
  for (int y = 0; y < height; ++y) {
    for (int x = 0; x < width; ++x) {
      const std::size_t index = static_cast<std::size_t>(y) * width + x;

      const float center = horizontal[index];

      if (!std::isfinite(center)) {
        smoothed[index] = center;
        continue;
      }

      float weightedSum = 0.0f;
      float weightSum = 0.0f;

      for (int k = -radius; k <= radius; ++k) {
        const int ny = y + k;

        if (ny < 0 || ny >= height)
          continue;

        const float value =
            horizontal[static_cast<std::size_t>(ny) * width + x];

        if (!std::isfinite(value))
          continue;

        const float weight = kernel[k + radius];

        weightedSum += value * weight;
        weightSum += weight;
      }

      smoothed[index] = weightSum > 0.0f ? weightedSum / weightSum : center;
    }
  }

  elevation = std::move(smoothed);
}

} // namespace

bool DEMReader::loadDem(const QString &fileName, DEMData &out) {
  GDALAllRegister();
  out = DEMData{};

  GDALDataset *dataset = static_cast<GDALDataset *>(
      GDALOpen(fileName.toLocal8Bit().constData(), GA_ReadOnly));

  if (!dataset) {
    qWarning() << "[DEM] Не удалось открыть DEM:" << fileName;
    return false;
  }

  DEMData result;

  const int width = dataset->GetRasterXSize();
  const int height = dataset->GetRasterYSize();

  if (width < 2 || height < 2 || dataset->GetRasterCount() < 1) {
    GDALClose(dataset);
    return false;
  }

  GDALRasterBand *band = dataset->GetRasterBand(1);

  if (!band) {
    GDALClose(dataset);
    return false;
  }

  const char *projection = dataset->GetProjectionRef();
  result.projectionWkt = projection ? QString::fromUtf8(projection) : QString();

  if (dataset->GetGeoTransform(result.geoTransform) != CE_None) {
    GDALClose(dataset);
    return false;
  }

  result.width = width;
  result.height = height;

  int hasNoData = 0;
  const double noData = band->GetNoDataValue(&hasNoData);

  const double scale = band->GetScale();
  const double offset = band->GetOffset();

  const double actualScale = scale == 0.0 ? 1.0 : scale;
  const double actualOffset = offset;

  result.elevation.resize(static_cast<std::size_t>(width) * height);

  const CPLErr readResult =
      band->RasterIO(GF_Read, 0, 0, width, height, result.elevation.data(),
                     width, height, GDT_Float32, 0, 0);

  GDALClose(dataset);

  if (readResult != CE_None)
    return false;

  // Применяем scale и offset.
  for (float &z : result.elevation) {
    if (!std::isfinite(z) || (hasNoData && z == static_cast<float>(noData))) {
      z = std::numeric_limits<float>::quiet_NaN();
      continue;
    }

    z = static_cast<float>(static_cast<double>(z) * actualScale + actualOffset);
  }

  // Gaussian Blur.
  constexpr float smoothingSigma = 6.0f;

  smoothElevation(result.elevation, width, height, smoothingSigma);

  // Вычисляем диапазон высот уже после сглаживания.
  float minZ = std::numeric_limits<float>::max();
  float maxZ = std::numeric_limits<float>::lowest();

  bool hasValidHeight = false;

  for (float z : result.elevation) {
    if (!std::isfinite(z))
      continue;

    minZ = std::min(minZ, z);
    maxZ = std::max(maxZ, z);

    hasValidHeight = true;
  }

  if (!hasValidHeight)
    return false;

  result.minElevation = minZ;
  result.maxElevation = maxZ;

  qDebug() << "[DEM] Loaded:" << width << "x" << height << "Elevation:" << minZ
           << "-" << maxZ << "Gaussian sigma:" << smoothingSigma;

  out = std::move(result);

  return true;
}
