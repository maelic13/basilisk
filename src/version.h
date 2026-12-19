#pragma once

#include <string>
#include <string_view>

// The name the engine reports: "Basilisk 1.11.0" for a release, "Basilisk
// dev-<commit date>-<8 hash characters>" for a development build, with "-m"
// after the date when the tree had changes, and "nogit" when git was not
// available.
std::string engine_version_info();

// The formatting itself, separate so it can be tested without a build's git
// state. An empty date means the compile date is used.
std::string format_engine_version(std::string_view name, std::string_view version,
                                  std::string_view git_date, std::string_view git_sha,
                                  bool modified, std::string_view dev_id = {});
