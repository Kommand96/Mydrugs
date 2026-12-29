#pragma once
// Ponte di Joi: HashGraph non usa le strutture impacchettate di sdsl, ma hash_map.hpp ne nomina una in una specializzazione. Basta questa forma vuota.
#include <cstddef>
#include <cstdint>
#include <functional>
#include <memory>
#include <string>
#include <vector>
namespace bdsg { struct STLBackend {}; struct CompatBackend {}; struct MappedBackend {}; namespace yomo { template<typename T> using Allocator = std::allocator<T>; } template<typename Backend = void> struct PackedVector { size_t size() const { return 0; } uint64_t get(size_t) const { return 0; } }; }
