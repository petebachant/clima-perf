# Most expensive GPU kernels in the nightly AMIP

From the 2026-12-30 nightly, [build 1720](https://buildkite.com/clima/climacoupler-coarse-nightly-amip/builds/1720) of `climacoupler-coarse-nightly-amip` at ClimaCoupler.jl `fc17bbf1`: the Nsight Systems kernel summary of the profiled steps of the `amip_progedmf_1m_land_he16` configuration, 3,292 ms of GPU kernel time in all. The top 25 of 330 kernels are shown; `results/amip-gpu-kernels-latest.csv` has them all.

| # | Kernel | Source | GPU time (%) | Total (ms) | Calls | Avg (µs) |
|--:|---|---|--:|--:|--:|--:|
| 1 | `run_coupled_1m_edmfx_worklist` | `ClimaAtmos src_parameterized_tendencies_microphysics_coupled_sweep_worklist_1m.jl:630` | 22.0 | 723.5 | 3,160 | 229.0 |
| 2 | `launch_column_kernel` | `ClimaAtmos src_prognostic_equations_column_physics_edmf_step.jl:376` | 11.4 | 376.0 | 440 | 854.5 |
| 3 | `call_f_from_thread` |  | 10.7 | 353.8 | 6,320 | 56.0 |
| 4 | `run_coupled_1m_edmfx_worklist` | `ClimaAtmos src_parameterized_tendencies_microphysics_coupled_sweep_worklist_1m.jl:642` | 7.9 | 260.6 | 3,160 | 82.5 |
| 5 | `launch_cov_cache_cf_edmf` | `ClimaAtmos src_parameterized_tendencies_microphysics_cloud_fraction.jl:1785` | 3.9 | 128.1 | 100 | 1,281.2 |
| 6 | `horizontal_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:107` | 3.6 | 119.4 | 80 | 1,492.7 |
| 7 | `set_prognostic_edmf_nonequilibrium_quantities` | `ClimaAtmos src_cache_prognostic_edmf_precomputed_quantities.jl:412` | 3.1 | 101.0 | 200 | 505.1 |
| 8 | `invert_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:376` | 2.4 | 78.2 | 60 | 1,303.3 |
| 9 | `dss_pairs_internal` | `ClimaCore src_Fields_Fields.jl:702` | 2.3 | 75.8 | 1,200 | 63.1 |
| 10 | `group_solve_CUDA` |  | 2.2 | 73.7 | 1 | 73,688.1 |
| 11 | `group_solve_CUDA` |  | 1.8 | 59.6 | 1 | 59,616.9 |
| 12 | `apply_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:369` | 1.8 | 57.7 | 80 | 721.1 |
| 13 | `prep_hyperdiffusion_tendency` | `ClimaAtmos src_prognostic_equations_hyperdiffusion.jl:187` | 1.5 | 50.6 | 80 | 632.3 |
| 14 | `viscous_sponge_tendency` | `ClimaAtmos src_parameterized_tendencies_sponge_viscous_sponge.jl:83` | 1.4 | 46.7 | 80 | 584.2 |
| 15 | `enforce_edmf_updraft_constraints` | `ClimaAtmos src_prognostic_equations_mass_flux_closures.jl:317` | 0.8 | 25.8 | 80 | 322.2 |
| 16 | `assemble_block_rows` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:218` | 0.7 | 24.2 | 60 | 402.9 |
| 17 | `gpu_broadcast_kernel_linear` |  | 0.7 | 24.0 | 900 | 26.6 |
| 18 | `invert_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_block_tridiagonal_jacobian.jl:356` | 0.7 | 23.4 | 420 | 55.8 |
| 19 | `gpu_broadcast_kernel_linear` |  | 0.7 | 23.4 | 740 | 31.6 |
| 20 | `gpu_broadcast_kernel_linear` |  | 0.7 | 21.9 | 380 | 57.6 |
| 21 | `additional_tendency` | `ClimaAtmos src_prognostic_equations_remaining_tendency.jl:161` | 0.6 | 21.2 | 80 | 265.0 |
| 22 | `update_advection_jacobian` | `ClimaAtmos src_prognostic_equations_implicit_manual_sparse_jacobian.jl:384` | 0.6 | 20.7 | 60 | 344.5 |
| 23 | `set_buoyancy_gradient_inputs` | `ClimaAtmos src_prognostic_equations_eddy_diffusion_closures.jl:383` | 0.6 | 19.7 | 100 | 197.4 |
| 24 | `gpu_broadcast_kernel_linear` |  | 0.6 | 19.5 | 900 | 21.6 |
| 25 | `explicit_vertical_advection_tendency` | `ClimaAtmos src_prognostic_equations_advection.jl:261` | 0.6 | 19.4 | 80 | 242.4 |
