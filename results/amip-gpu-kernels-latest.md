# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-25 nightly, [build 1718](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1718) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `d6b2ef6c`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 3,052 ms of GPU kernel time in all. The top 25 of 330 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `run_coupled_1m_edmfx_worklist` | `ClimaAtmos src_parameterized_tendencies_microphysics_coupled_sweep_worklist_1m.jl:608` | 16.5 | 502.2 | 3,156 | 159.1 |
| 2 | `launch_column_kernel` | `ClimaAtmos src_prognostic_equations_column_physics_edmf_step.jl:376` | 12.3 | 374.4 | 440 | 851.0 |
| 3 | `call_f_from_thread` |  | 11.4 | 347.6 | 6,312 | 55.1 |
| 4 | `run_coupled_1m_edmfx_worklist` | `ClimaAtmos src_parameterized_tendencies_microphysics_coupled_sweep_worklist_1m.jl:620` | 8.4 | 257.6 | 3,156 | 81.6 |
| 5 | `launch_cov_cache_cf_edmf` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:1785` | 4.2 | 127.9 | 100 | 1,278.8 |
| 6 | `horizontal_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:107` | 3.9 | 119.6 | 80 | 1,495.5 |
| 7 | `set_prognostic_edmf_nonequilibrium_quantities` | `ClimaAtmos src_cache_prognostic_edmf_precomputed_quantities.jl:412` | 3.3 | 100.9 | 200 | 504.7 |
| 8 | `invert_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:376` | 2.6 | 78.3 | 60 | 1,305.6 |
| 9 | `dss_pairs_internal` | `ClimaCore src_Fields_Fields.jl:702` | 2.5 | 75.7 | 1,200 | 63.1 |
| 10 | `group_solve_CUDA` |  | 2.4 | 73.6 | 1 | 73,649.2 |
| 11 | `group_solve_CUDA` |  | 1.9 | 59.1 | 1 | 59,083.8 |
| 12 | `apply_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:369` | 1.9 | 57.9 | 80 | 723.6 |
| 13 | `prep_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:187` | 1.6 | 50.3 | 80 | 628.5 |
| 14 | `viscous_sponge_tendency` | `ClimaAtmos src_parameterized_tendencies_sponge_viscous_sponge.jl:83` | 1.5 | 46.8 | 80 | 584.6 |
| 15 | `enforce_edmf_updraft_constraints` | `ClimaAtmos src_prognostic_equations_mass_flux_closures.jl:317` | 0.8 | 25.8 | 80 | 322.3 |
| 16 | `assemble_block_rows` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:218` | 0.8 | 24.1 | 60 | 401.2 |
| 17 | `gpu_broadcast_kernel_linear` |  | 0.8 | 23.9 | 900 | 26.5 |
| 18 | `invert_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:356` | 0.8 | 23.6 | 420 | 56.1 |
| 19 | `gpu_broadcast_kernel_linear` |  | 0.8 | 23.4 | 740 | 31.6 |
| 20 | `gpu_broadcast_kernel_linear` |  | 0.7 | 21.9 | 380 | 57.7 |
| 21 | `additional_tendency` | `ClimaAtmos src_prognostic_equations_remaining_tendency.jl:161` | 0.7 | 21.2 | 80 | 264.4 |
| 22 | `update_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:384` | 0.7 | 20.7 | 60 | 345.7 |
| 23 | `explicit_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:261` | 0.6 | 19.5 | 80 | 243.8 |
| 24 | `gpu_broadcast_kernel_linear` |  | 0.6 | 19.4 | 900 | 21.6 |
| 25 | `apply_tracer_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:567` | 0.6 | 18.9 | 80 | 236.2 |
