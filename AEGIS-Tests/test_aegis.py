# ==========================================
# AEGIS COGNITIVE RUNTIME PLATFORM
# PROPRIETARY AND CONFIDENTIAL
# Copyright (c) 2024-2026 Wahyu Nur Iman. 
# All rights reserved.
# ==========================================

import os
import sys
import time
import json
import unittest

# Add AEGIS paths to sys.path so we can import the modules
aegis_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "aegis"))
sys.path.append(os.path.join(aegis_root, 'AEGIS-Compiler'))
sys.path.append(os.path.join(aegis_root, 'AEGIS-Runtime'))
import importlib.util

# Load build.py dynamically to avoid naming conflict with stdlib 'build'
spec = importlib.util.spec_from_file_location("aegis_build", os.path.join(aegis_root, 'AEGIS-Compiler', 'build.py'))
aegis_build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(aegis_build)

import kernel_runner

class TestAegisArchitecture(unittest.TestCase):
    
    @classmethod
    def setUpClass(cls):
        print("\n[TEST] Initializing AEGIS Test Environment...")
        cls.aegis_root = aegis_root
        aegis_build.build_cognitive_pipeline()
        
    def test_1_knowledge_compiler(self):
        print("\n[TEST] Testing Knowledge Compiler (build.py)...")
        start_time = time.time()
        
        # Run the compiler
        aegis_build.build_cognitive_pipeline()
        
        end_time = time.time()
        elapsed_ms = (end_time - start_time) * 1000
        
        def read(name):
            with open(os.path.join(self.aegis_root, name), encoding="utf-8") as stream:
                return json.load(stream)

        image = read("runtime_image.json")
        graph = read("knowledge.graph.json")
        self.assertEqual(image["kernel_version"], "v12.0.0-real-engine")
        self.assertGreater(len(graph["nodes"]), 0)
        self.assertEqual(image["memory_snapshot"]["L5_evolution"], f"nodes:{len(graph['nodes'])}")
        sequence = read("instruction_graph.json")["sequence"]
        self.assertEqual([s["opcode"] for s in sequence], [f"0x{i:02X}" for i in range(1, 12)])
        self.assertEqual(sequence, kernel_runner.AegisVirtualMachine(self.aegis_root).dispatcher.pipeline_sequence)
        print(f"       -> SUCCESS: Compiled 3 Cognitive Graphs in {elapsed_ms:.2f} ms")

    def test_2_kernel_runtime(self):
        print("\n[TEST] Testing Cognitive Kernel (kernel_runner.py)...")
        start_time = time.time()
        
        vm = kernel_runner.AegisVirtualMachine(self.aegis_root)
        vm.boot()
        
        sequence = vm.dispatcher.pipeline_sequence
        self.assertEqual(len(sequence), 11)
        self.assertEqual(sequence[0]["name"], "OBSERVE")
        self.assertEqual(sequence[-1]["name"], "LEARN")

        # Execute the event loop
        vm.execute_event_loop("UNIT TEST DIAGNOSTIC TASK")
        
        end_time = time.time()
        elapsed_sec = (end_time - start_time)
        print(f"       -> SUCCESS: Kernel executed 11-Tick Cognitive Pipeline in {elapsed_sec:.2f} seconds")

if __name__ == '__main__':
    unittest.main(verbosity=2)
