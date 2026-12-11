%% Run shape-Beff OFF/ON comparison and export reviewed results

clearvars;
close all;
clc;

model_dir = fileparts(mfilename("fullpath"));
model_name = "MSR_Axial_Shape_Beff_System";
model_file = fullfile(model_dir, model_name + ".slx");
input_file = fullfile(model_dir, model_name + "_Input.m");
results_dir = fullfile(model_dir, "results");

assert(isfile(model_file), "Model file was not found: %s", model_file);
assert(isfile(input_file), "Input file was not found: %s", input_file);
if ~isfolder(results_dir); mkdir(results_dir); end

run(input_file);
if ~bdIsLoaded(model_name); load_system(model_file); end

% Identical axial-shape and thermal inputs; only the Beff correction changes.
enable_shape_beff = 0.0;
out_off = sim(model_name, "StopTime", num2str(t_stop));
enable_shape_beff = 1.0;
out_on = sim(model_name, "StopTime", num2str(t_stop));

power_off = get_series(out_off, "power_norm_out");
power_on = get_series(out_on, "power_norm_out");
beff_on = get_series(out_on, "beta_eff_pcm_out");
loss_on = get_series(out_on, "beff_loss_pcm_out");
rho_shape_on = get_series(out_on, "rho_shape_pcm_out");
rho_thermal_on = get_series(out_on, "rho_thermal_pcm_out");
rho_effective_on = get_series(out_on, "rho_effective_pcm_out");
T_core_off = get_series(out_off, "T_core_C_out");
T_core_on = get_series(out_on, "T_core_C_out");
T_primary_on = get_series(out_on, "T_primary_C_out");
T_secondary_on = get_series(out_on, "T_secondary_C_out");
Q_hx_on = get_series(out_on, "Q_HX_MW_out");
Q_load_on = get_series(out_on, "Q_load_MW_out");
dz_on = get_series(out_on, "delta_zP_cm_out");
D_on = get_series(out_on, "D_L2_percent_out");

%% Main comparison figure
figure("Name", "MSR axial-shape Beff system response", ...
    "Color", "w", "Position", [100 80 1100 820]);

subplot(2,2,1);
plot(power_off.Time, power_off.Data, "--", "LineWidth", 1.3, ...
    "DisplayName", "Shape correction OFF"); hold on;
plot(power_on.Time, power_on.Data, "LineWidth", 1.6, ...
    "DisplayName", "Shape correction ON");
grid on; xlabel("Time [s]"); ylabel("Normalized core power [-]");
title("Core-power response"); legend("Location", "best");

subplot(2,2,2);
plot(beff_on.Time, beff_on.Data, "LineWidth", 1.6, "DisplayName", "Flow Beff"); hold on;
plot(loss_on.Time, loss_on.Data, "LineWidth", 1.4, "DisplayName", "Shape Beff loss");
grid on; xlabel("Time [s]"); ylabel("pcm");
title("Output-shape-dependent Beff"); legend("Location", "best");

subplot(2,2,3);
plot(rho_shape_on.Time, rho_shape_on.Data, "LineWidth", 1.5, "DisplayName", "Equivalent shape rho"); hold on;
plot(rho_thermal_on.Time, rho_thermal_on.Data, "LineWidth", 1.5, "DisplayName", "Fuel-temperature feedback");
plot(rho_effective_on.Time, rho_effective_on.Data, "k", "LineWidth", 1.5, "DisplayName", "Effective incremental rho");
grid on; xlabel("Time [s]"); ylabel("Reactivity [pcm]");
title("Core-reactivity contributions"); legend("Location", "best");

subplot(2,2,4);
plot(T_core_on.Time, T_core_on.Data, "LineWidth", 1.6, "DisplayName", "Core/fuel"); hold on;
plot(T_primary_on.Time, T_primary_on.Data, "LineWidth", 1.5, "DisplayName", "Primary HX lump");
plot(T_secondary_on.Time, T_secondary_on.Data, "LineWidth", 1.5, "DisplayName", "Secondary salt");
grid on; xlabel("Time [s]"); ylabel("Temperature [degC]");
title("Primary-secondary thermal response"); legend("Location", "best");

sgtitle(sprintf("Axial shape event: delta z_P=%+.3f cm, D_{L2}=%.3f%%", ...
    delta_zP_final_cm, D_L2_final_percent));
comparison_png = fullfile(results_dir, "MSR_Axial_Shape_Beff_System_Response.png");
exportgraphics(gcf, comparison_png, "Resolution", 220);

%% Heat-balance and input figure
figure("Name", "MSR shape input and heat-transfer response", ...
    "Color", "w", "Position", [150 120 950 680]);
subplot(3,1,1);
plot(dz_on.Time, dz_on.Data, "LineWidth", 1.5); hold on;
plot(D_on.Time, D_on.Data, "LineWidth", 1.5);
grid on; ylabel("Shape metrics"); legend("delta z_P [cm]", "D_{L2} [%]", "Location", "best");
title("Axial-power-shape input");
subplot(3,1,2);
plot(Q_hx_on.Time, Q_hx_on.Data, "LineWidth", 1.5); hold on;
plot(Q_load_on.Time, Q_load_on.Data, "LineWidth", 1.5);
grid on; ylabel("Heat transfer [MW]"); legend("Primary-to-secondary", "Secondary load", "Location", "best");
title("Heat-transfer response");
subplot(3,1,3);
plot(T_core_off.Time, T_core_off.Data, "--", "LineWidth", 1.3, "DisplayName", "Core T, correction OFF"); hold on;
plot(T_core_on.Time, T_core_on.Data, "LineWidth", 1.5, "DisplayName", "Core T, correction ON");
grid on; xlabel("Time [s]"); ylabel("Core temperature [degC]");
legend("Location", "best"); title("Thermal-feedback comparison");
heat_png = fullfile(results_dir, "MSR_Axial_Shape_Beff_Heat_Balance.png");
exportgraphics(gcf, heat_png, "Resolution", 220);

%% Exact time histories and scalar summary
time_history = table( ...
    power_on.Time, power_on.Data, beff_on.Data, loss_on.Data, ...
    rho_shape_on.Data, rho_thermal_on.Data, rho_effective_on.Data, ...
    T_core_on.Data, T_primary_on.Data, T_secondary_on.Data, ...
    Q_hx_on.Data, Q_load_on.Data, dz_on.Data, D_on.Data, ...
    'VariableNames', {'time_s', 'power_norm', 'beta_eff_pcm', ...
    'beff_loss_pcm', 'rho_shape_pcm', 'rho_thermal_pcm', ...
    'rho_effective_pcm', 'T_core_C', 'T_primary_C', 'T_secondary_C', ...
    'Q_HX_MW', 'Q_load_MW', 'delta_zP_cm', 'D_L2_percent'});
writetable(time_history, fullfile(results_dir, "shape_enabled_time_history.csv"));

summary = table( ...
    delta_zP_final_cm, D_L2_final_percent, loss_on.Data(end), ...
    beta_flow_reference*1e5, beff_on.Data(end), ...
    min(power_on.Data), power_on.Data(end), power_off.Data(end), ...
    rho_shape_on.Data(end), rho_thermal_on.Data(end), rho_effective_on.Data(end), ...
    T_core_on.Data(end), T_primary_on.Data(end), T_secondary_on.Data(end), ...
    Q_hx_on.Data(end), Q_load_on.Data(end), ...
    'VariableNames', {'delta_zP_final_cm', 'D_L2_final_percent', ...
    'beff_loss_final_pcm', 'beff_reference_pcm', 'beff_final_pcm', ...
    'power_min', 'power_final_shape_on', 'power_final_shape_off', ...
    'rho_shape_final_pcm', 'rho_thermal_final_pcm', 'rho_effective_final_pcm', ...
    'T_core_final_C', 'T_primary_final_C', 'T_secondary_final_C', ...
    'Q_HX_final_MW', 'Q_load_final_MW'});
writetable(summary, fullfile(results_dir, "simulation_summary.csv"));
save(fullfile(results_dir, "simulation_results.mat"), ...
    "time_history", "summary", "out_on", "out_off");

fprintf("\nShape-Beff comparison completed.\n");
disp(summary);
fprintf("Wrote %s\n", comparison_png);
fprintf("Wrote %s\n", heat_png);

close_system(model_name, 0);

function output = get_series(simulation_output, variable_name)
output = simulation_output.get(variable_name);
assert(isa(output, "timeseries"), "Expected timeseries output: %s", variable_name);
end
