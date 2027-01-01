#pragma once
// Ponte di Joi: l'handle.hpp di vg include protobuf (vg.pb.h), che qui non serve. Sono gli stessi nomi, senza protobuf.
#include <handlegraph/util.hpp>
#include <handlegraph/handle_graph.hpp>
#include <handlegraph/path_handle_graph.hpp>
#include <handlegraph/mutable_path_deletable_handle_graph.hpp>
#include <handlegraph/algorithms/topological_sort.hpp>
#include <handlegraph/algorithms/count_walks.hpp>
#include <handlegraph/algorithms/is_acyclic.hpp>
#include <handlegraph/algorithms/find_tips.hpp>
#include <handlegraph/algorithms/apply_orientations.hpp>
#include <handlegraph/algorithms/weakly_connected_components.hpp>
#include <bdsg/internal/hash_map.hpp>
#include <functional>
#include <map>
#include <set>
#include <unordered_map>
#include <unordered_set>
namespace vg {
using namespace std;
namespace handlealgs = handlegraph::algorithms;
using handle_t = handlegraph::handle_t; using nid_t = handlegraph::nid_t; using id_t = handlegraph::nid_t; using path_handle_t = handlegraph::path_handle_t; using step_handle_t = handlegraph::step_handle_t; using edge_t = handlegraph::edge_t;
using HandleGraph = handlegraph::HandleGraph; using MutableHandleGraph = handlegraph::MutableHandleGraph; using PathHandleGraph = handlegraph::PathHandleGraph; using MutablePathMutableHandleGraph = handlegraph::MutablePathMutableHandleGraph;
using handlegraph::as_integer; using handlegraph::as_handle;
}
