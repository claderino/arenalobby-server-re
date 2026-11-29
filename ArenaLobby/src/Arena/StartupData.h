#pragma once
#include <string>

namespace arena {
class ArenaConfig;

// Loads the XML data tables and reproduces the original's startup diagnostics.
bool LoadStartupData(const ArenaConfig& config, const std::wstring& configFileDir);
} // namespace arena
