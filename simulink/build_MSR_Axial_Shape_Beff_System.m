%% Build MSR_Axial_Shape_Beff_System.slx
% Creates a standalone, simple MSR system simulator with:
%   axial-shape Beff correction, six-group point kinetics,
%   lumped primary loop, heat exchanger, and secondary/load loop.

clearvars;
close all;
clc;

model_dir = fileparts(mfilename("fullpath"));
model = "MSR_Axial_Shape_Beff_System";
model_file = fullfile(model_dir, model + ".slx");
input_file = fullfile(model_dir, model + "_Input.m");

assert(isfile(input_file), "Input file was not found: %s", input_file);
if bdIsLoaded(model); close_system(model, 0); end
if isfile(model_file); delete(model_file); end

load_system("simulink");
new_system(model);
open_system(model);

init_command = strjoin([ ...
    "modelFile = get_param(bdroot,'FileName');" ...
    "inputFile = fullfile(fileparts(modelFile),'MSR_Axial_Shape_Beff_System_Input.m');" ...
    "assert(isfile(inputFile),'Input file was not found: %s',inputFile);" ...
    "run(inputFile);"], newline);

set_param(model, ...
    "Solver", "ode15s", ...
    "StopTime", "t_stop", ...
    "MaxStep", "max_step", ...
    "ReturnWorkspaceOutputs", "on", ...
    "InitFcn", init_command, ...
    "Description", [ ...
        "Simple primary-secondary MSR system simulator. " ...
        "Axial power-shape metrics change flow-effective Beff; " ...
        "the correction is propagated through six-group kinetics " ...
        "and lumped thermal feedback without double counting reactivity."]);

title_note = Simulink.Annotation(model, ...
    "AXIAL POWER SHAPE -> Beff -> CORE KINETICS -> PRIMARY / SECONDARY SYSTEM");
title_note.Position = [60 20 1160 30];
title_note.FontSize = 16;
title_note.FontWeight = "bold";

%% Scenario sources
add_block("simulink/Sources/Step", model + "/Axial_Centroid_Shift_cm", ...
    "Time", "shape_event_time_s", "Before", "delta_zP_initial_cm", ...
    "After", "delta_zP_final_cm", "Position", [45 105 135 145]);
add_block("simulink/Sources/Step", model + "/Axial_L2_Distortion_pct", ...
    "Time", "shape_event_time_s", "Before", "D_L2_initial_percent", ...
    "After", "D_L2_final_percent", "Position", [45 180 135 220]);
add_block("simulink/Sources/Step", model + "/External_Reactivity", ...
    "Time", "rho_external_step_time_s", "Before", "rho_external_initial", ...
    "After", "rho_external_final", "Position", [45 305 135 345]);

%% Main subsystems
shape = model + "/Axial_Shape_to_Beff";
kinetics = model + "/Six_Group_Core_Kinetics";
thermal = model + "/Primary_Secondary_Thermal_System";
logging = model + "/Results_and_Logging";

add_block("simulink/Ports & Subsystems/Subsystem", shape, ...
    "Position", [220 95 475 235]);
clear_subsystem(shape); build_shape_subsystem(shape); set_icon(shape, "Axial Shape to Beff");

add_block("simulink/Ports & Subsystems/Subsystem", kinetics, ...
    "Position", [565 250 850 430]);
clear_subsystem(kinetics); build_kinetics_subsystem(kinetics); set_icon(kinetics, "Six-Group Core Kinetics");

add_block("simulink/Ports & Subsystems/Subsystem", thermal, ...
    "Position", [945 250 1245 430]);
clear_subsystem(thermal); build_thermal_subsystem(thermal); set_icon(thermal, "Primary / Secondary Thermal System");

add_block("simulink/Ports & Subsystems/Subsystem", logging, ...
    "Position", [1335 75 1650 500]);
clear_subsystem(logging); build_logging_subsystem(logging); set_icon(logging, "Results, Scopes and Logging");

%% Unit conversions and effective reactivity indicator
add_block("simulink/Math Operations/Gain", model + "/External_rho_to_pcm", ...
    "Gain", "1e5", "Position", [190 300 265 340]);
add_block("simulink/Math Operations/Gain", model + "/Thermal_rho_to_pcm", ...
    "Gain", "1e5", "Position", [1010 475 1085 515]);
add_block("simulink/Math Operations/Gain", model + "/Total_rho_to_pcm", ...
    "Gain", "1e5", "Position", [890 455 965 495]);
add_block("simulink/Math Operations/Sum", model + "/Effective_incremental_rho", ...
    "Inputs", "+++", "Position", [570 535 610 615]);
add_block("simulink/Math Operations/Gain", model + "/Effective_rho_to_pcm", ...
    "Gain", "1e5", "Position", [650 555 735 595]);

%% Main signal connections
add_line(model, "Axial_Centroid_Shift_cm/1", "Axial_Shape_to_Beff/1", "autorouting", "on");
add_line(model, "Axial_L2_Distortion_pct/1", "Axial_Shape_to_Beff/2", "autorouting", "on");
add_line(model, "External_Reactivity/1", "Six_Group_Core_Kinetics/1", "autorouting", "on");
add_line(model, "Primary_Secondary_Thermal_System/1", "Six_Group_Core_Kinetics/2", "autorouting", "on");
add_line(model, "Axial_Shape_to_Beff/1", "Six_Group_Core_Kinetics/3", "autorouting", "on");
add_line(model, "Six_Group_Core_Kinetics/1", "Primary_Secondary_Thermal_System/1", "autorouting", "on");

add_line(model, "External_Reactivity/1", "External_rho_to_pcm/1", "autorouting", "on");
add_line(model, "Primary_Secondary_Thermal_System/1", "Thermal_rho_to_pcm/1", "autorouting", "on");
add_line(model, "Six_Group_Core_Kinetics/2", "Total_rho_to_pcm/1", "autorouting", "on");
add_line(model, "External_Reactivity/1", "Effective_incremental_rho/1", "autorouting", "on");
add_line(model, "Primary_Secondary_Thermal_System/1", "Effective_incremental_rho/2", "autorouting", "on");
add_line(model, "Axial_Shape_to_Beff/4", "Effective_incremental_rho/3", "autorouting", "on");
add_line(model, "Effective_incremental_rho/1", "Effective_rho_to_pcm/1", "autorouting", "on");

%% Logging: 15 reviewed signals
connections = [ ...
    "Six_Group_Core_Kinetics/1", ...       % 1 power
    "Axial_Shape_to_Beff/2", ...           % 2 Beff pcm
    "Axial_Shape_to_Beff/3", ...           % 3 loss pcm
    "Axial_Shape_to_Beff/5", ...           % 4 shape rho pcm
    "Thermal_rho_to_pcm/1", ...            % 5 thermal rho pcm
    "Effective_rho_to_pcm/1", ...          % 6 effective rho pcm
    "Total_rho_to_pcm/1", ...              % 7 actual rho total pcm
    "Primary_Secondary_Thermal_System/2", ... % 8 Tcore
    "Primary_Secondary_Thermal_System/3", ... % 9 Tprimary
    "Primary_Secondary_Thermal_System/4", ... % 10 Tsecondary
    "Primary_Secondary_Thermal_System/5", ... % 11 Qhx MW
    "Primary_Secondary_Thermal_System/6", ... % 12 Qload MW
    "Axial_Centroid_Shift_cm/1", ...        % 13 dz
    "Axial_L2_Distortion_pct/1", ...        % 14 L2
    "External_rho_to_pcm/1" ...             % 15 external rho
];
for index = 1:numel(connections)
    add_line(model, connections(index), "Results_and_Logging/" + index, "autorouting", "on");
end

method_text = "Shape model: loss[pcm] = 3.144881*delta_zP[cm] + 0.146873*D_L2[%]" + newline + ...
    "beta_flow(t) = beta_flow,ref - loss*1e-5.  The equivalent shape reactivity is logged only;" + newline + ...
    "it is not added again to the kinetics reactivity input.";
method_note = Simulink.Annotation(model, method_text);
method_note.Position = [220 465 760 90];
method_note.Interpreter = "off";

try
    Simulink.BlockDiagram.arrangeSystem(shape);
    Simulink.BlockDiagram.arrangeSystem(thermal);
catch
end
clean_routes(model);
save_system(model, model_file);
set_param(model, "SimulationCommand", "update");
save_system(model, model_file);
close_system(model, 0);
fprintf("Created %s\n", model_file);

%% Local functions
function clear_subsystem(path)
try
    Simulink.SubSystem.deleteContents(path);
catch
    blocks = find_system(path, "SearchDepth", 1, "Type", "Block");
    for index = 1:numel(blocks)
        if ~strcmp(blocks{index}, char(path)); delete_block(blocks{index}); end
    end
end
end

function set_icon(path, label)
label = replace(string(label), "'", "''");
set_param(path, "Mask", "on", "MaskDisplay", "disp('" + label + "')");
end

function clean_routes(path)
try
    lines = find_system(path, "FindAll", "on", "SearchDepth", 1, "Type", "line");
    for index = 1:numel(lines)
        try; Simulink.BlockDiagram.routeLine(lines(index)); catch; end
    end
catch
end
end

function build_shape_subsystem(path)
add_block("simulink/Sources/In1", path + "/delta_zP_cm", "Port", "1", "Position", [35 70 65 90]);
add_block("simulink/Sources/In1", path + "/D_L2_percent", "Port", "2", "Position", [35 145 65 165]);
add_block("simulink/Math Operations/Gain", path + "/Centroid_Coefficient", ...
    "Gain", "shape_loss_dz_coefficient_pcm_per_cm", "Position", [115 60 245 100]);
add_block("simulink/Math Operations/Gain", path + "/L2_Coefficient", ...
    "Gain", "shape_loss_L2_coefficient_pcm_per_percent", "Position", [115 135 245 175]);
add_block("simulink/Math Operations/Sum", path + "/Loss_Model_pcm", ...
    "Inputs", "++", "Position", [295 85 335 150]);
add_block("simulink/Math Operations/Gain", path + "/Enable_Shape_Correction", ...
    "Gain", "enable_shape_beff", "Position", [375 95 500 135]);
add_block("simulink/Discontinuities/Saturation", path + "/Validated_Range_Limit", ...
    "LowerLimit", "shape_loss_min_pcm", "UpperLimit", "shape_loss_max_pcm", ...
    "Position", [550 90 675 140]);
add_block("simulink/Math Operations/Gain", path + "/pcm_to_fraction", ...
    "Gain", "1e-5", "Position", [720 90 790 130]);
add_block("simulink/Sources/Constant", path + "/Reference_Flow_Beff", ...
    "Value", "beta_flow_reference", "Position", [700 30 815 60]);
add_block("simulink/Math Operations/Sum", path + "/Current_Flow_Beff", ...
    "Inputs", "+-", "Position", [855 45 895 115]);
add_block("simulink/Math Operations/Gain", path + "/Beff_to_pcm", ...
    "Gain", "1e5", "Position", [945 50 1020 90]);
add_block("simulink/Math Operations/Gain", path + "/Equivalent_rho_fraction", ...
    "Gain", "-1e-5", "Position", [720 165 810 205]);
add_block("simulink/Math Operations/Gain", path + "/Equivalent_rho_pcm", ...
    "Gain", "-1", "Position", [720 225 810 265]);

out_names = ["beta_eff", "beta_eff_pcm", "beff_loss_pcm", "rho_shape_equiv", "rho_shape_equiv_pcm"];
out_y = [55 105 155 205 255];
for index = 1:numel(out_names)
    add_block("simulink/Sinks/Out1", path + "/" + out_names(index), ...
        "Port", string(index), "Position", [1080 out_y(index) 1110 out_y(index)+20]);
end

add_line(path, "delta_zP_cm/1", "Centroid_Coefficient/1");
add_line(path, "D_L2_percent/1", "L2_Coefficient/1");
add_line(path, "Centroid_Coefficient/1", "Loss_Model_pcm/1");
add_line(path, "L2_Coefficient/1", "Loss_Model_pcm/2");
add_line(path, "Loss_Model_pcm/1", "Enable_Shape_Correction/1");
add_line(path, "Enable_Shape_Correction/1", "Validated_Range_Limit/1");
add_line(path, "Validated_Range_Limit/1", "pcm_to_fraction/1");
add_line(path, "Reference_Flow_Beff/1", "Current_Flow_Beff/1");
add_line(path, "pcm_to_fraction/1", "Current_Flow_Beff/2");
add_line(path, "Current_Flow_Beff/1", "Beff_to_pcm/1");
add_line(path, "Current_Flow_Beff/1", "beta_eff/1");
add_line(path, "Beff_to_pcm/1", "beta_eff_pcm/1");
add_line(path, "Validated_Range_Limit/1", "beff_loss_pcm/1");
add_line(path, "Validated_Range_Limit/1", "Equivalent_rho_fraction/1");
add_line(path, "Validated_Range_Limit/1", "Equivalent_rho_pcm/1");
add_line(path, "Equivalent_rho_fraction/1", "rho_shape_equiv/1");
add_line(path, "Equivalent_rho_pcm/1", "rho_shape_equiv_pcm/1");
end

function build_kinetics_subsystem(path)
add_block("simulink/Sources/In1", path + "/rho_external", "Port", "1", "Position", [30 45 60 65]);
add_block("simulink/Sources/In1", path + "/rho_thermal", "Port", "2", "Position", [30 95 60 115]);
add_block("simulink/Sources/In1", path + "/beta_eff_flow", "Port", "3", "Position", [30 165 60 185]);
add_block("simulink/Sources/Constant", path + "/Reference_Circulation_Bias", ...
    "Value", "rho_circulation_bias", "Position", [30 235 150 265]);
add_block("simulink/Math Operations/Sum", path + "/rho_total", ...
    "Inputs", "+++", "Position", [205 55 245 150]);
add_block("simulink/Sources/Constant", path + "/beta_static", ...
    "Value", "beta_static", "Position", [200 175 285 205]);
add_block("simulink/Math Operations/Sum", path + "/rho_minus_beta_static", ...
    "Inputs", "+-", "Position", [325 75 365 155]);
add_block("simulink/Math Operations/Product", path + "/Prompt_Product", ...
    "Inputs", "**", "Position", [420 85 460 135]);
add_block("simulink/Math Operations/Gain", path + "/Prompt_divide_Lambda", ...
    "Gain", "1/Lambda", "Position", [505 90 600 130]);
add_block("simulink/Math Operations/Sum", path + "/Neutron_Balance", ...
    "Inputs", "++", "Position", [650 100 690 175]);
add_block("simulink/Continuous/Integrator", path + "/Normalized_Power", ...
    "InitialCondition", "n0", "Position", [745 95 790 140]);
add_block("simulink/Signal Routing/Goto", path + "/Goto_Power", ...
    "GotoTag", "n_state", "TagVisibility", "local", "ShowName", "off", ...
    "Position", [825 100 885 130]);
add_block("simulink/Signal Routing/From", path + "/From_Power_Prompt", ...
    "GotoTag", "n_state", "ShowName", "off", "Position", [380 115 410 135]);

add_block("simulink/Math Operations/Sum", path + "/Delayed_Source_Sum", ...
    "Inputs", "++++++", "Position", [650 235 690 615]);

for index = 1:6
    y = 235 + (index-1)*70;
    prefix = "G" + index + "_";
    add_block("simulink/Signal Routing/From", path + "/" + prefix + "Power", ...
        "GotoTag", "n_state", "ShowName", "off", "Position", [85 y+15 120 y+35]);
    add_block("simulink/Math Operations/Gain", path + "/" + prefix + "BetaFraction", ...
        "Gain", "beta_flow_group_fraction(" + index + ")", "Position", [85 y-25 190 y+5]);
    add_block("simulink/Math Operations/Product", path + "/" + prefix + "Production", ...
        "Inputs", "**", "Position", [230 y 270 y+45]);
    add_block("simulink/Math Operations/Gain", path + "/" + prefix + "DivideLambda", ...
        "Gain", "1/Lambda", "Position", [310 y+5 385 y+40]);
    add_block("simulink/Math Operations/Sum", path + "/" + prefix + "Cdot", ...
        "Inputs", "+-", "Position", [445 y 485 y+55]);
    add_block("simulink/Continuous/Integrator", path + "/" + prefix + "C", ...
        "InitialCondition", "C0_eff(" + index + ")", "Position", [525 y+5 565 y+45]);
    add_block("simulink/Math Operations/Gain", path + "/" + prefix + "Decay", ...
        "Gain", "lambda_eff(" + index + ")", "Position", [585 y+5 630 y+40]);
    add_block("simulink/Math Operations/Gain", path + "/" + prefix + "MinusDecay", ...
        "Gain", "lambda_eff(" + index + ")", "Position", [395 y+50 435 y+85]);

    add_line(path, "beta_eff_flow/1", prefix + "BetaFraction/1", "autorouting", "on");
    add_line(path, prefix + "Power/1", prefix + "Production/2");
    add_line(path, prefix + "BetaFraction/1", prefix + "Production/1");
    add_line(path, prefix + "Production/1", prefix + "DivideLambda/1");
    add_line(path, prefix + "DivideLambda/1", prefix + "Cdot/1");
    add_line(path, prefix + "C/1", prefix + "MinusDecay/1", "autorouting", "on");
    add_line(path, prefix + "MinusDecay/1", prefix + "Cdot/2");
    add_line(path, prefix + "Cdot/1", prefix + "C/1");
    add_line(path, prefix + "C/1", prefix + "Decay/1");
    add_line(path, prefix + "Decay/1", "Delayed_Source_Sum/" + index, "autorouting", "on");
end

add_block("simulink/Sinks/Out1", path + "/power_norm", "Port", "1", "Position", [960 105 990 125]);
add_block("simulink/Sinks/Out1", path + "/rho_total_out", "Port", "2", "Position", [960 175 990 195]);
add_block("simulink/Sinks/Out1", path + "/delayed_source", "Port", "3", "Position", [960 245 990 265]);

add_line(path, "rho_external/1", "rho_total/1");
add_line(path, "rho_thermal/1", "rho_total/2");
add_line(path, "Reference_Circulation_Bias/1", "rho_total/3");
add_line(path, "rho_total/1", "rho_minus_beta_static/1");
add_line(path, "beta_static/1", "rho_minus_beta_static/2");
add_line(path, "rho_minus_beta_static/1", "Prompt_Product/1");
add_line(path, "From_Power_Prompt/1", "Prompt_Product/2");
add_line(path, "Prompt_Product/1", "Prompt_divide_Lambda/1");
add_line(path, "Prompt_divide_Lambda/1", "Neutron_Balance/1");
add_line(path, "Delayed_Source_Sum/1", "Neutron_Balance/2");
add_line(path, "Neutron_Balance/1", "Normalized_Power/1");
add_line(path, "Normalized_Power/1", "Goto_Power/1");
add_line(path, "Normalized_Power/1", "power_norm/1", "autorouting", "on");
add_line(path, "rho_total/1", "rho_total_out/1", "autorouting", "on");
add_line(path, "Delayed_Source_Sum/1", "delayed_source/1", "autorouting", "on");
end

function build_thermal_subsystem(path)
add_block("simulink/Sources/In1", path + "/power_norm", "Port", "1", "Position", [30 65 60 85]);
add_block("simulink/Math Operations/Gain", path + "/Fission_Power_W", ...
    "Gain", "P_rated_W", "Position", [105 55 205 95]);

add_block("simulink/Continuous/Integrator", path + "/T_core", ...
    "InitialCondition", "T_core_initial_C", "Position", [760 50 805 90]);
add_block("simulink/Continuous/Integrator", path + "/T_primary", ...
    "InitialCondition", "T_primary_initial_C", "Position", [760 180 805 220]);
add_block("simulink/Continuous/Integrator", path + "/T_secondary", ...
    "InitialCondition", "T_secondary_initial_C", "Position", [760 310 805 350]);
add_block("simulink/Sources/Constant", path + "/T_sink", ...
    "Value", "T_sink_C", "Position", [75 385 155 415]);

add_block("simulink/Math Operations/Sum", path + "/Core_minus_Primary", ...
    "Inputs", "+-", "Position", [175 125 215 185]);
add_block("simulink/Math Operations/Gain", path + "/Q_core_to_primary_W", ...
    "Gain", "K_primary_W_per_K", "Position", [260 135 390 175]);
add_block("simulink/Math Operations/Sum", path + "/Primary_minus_Secondary", ...
    "Inputs", "+-", "Position", [175 235 215 295]);
add_block("simulink/Math Operations/Gain", path + "/Q_HX_W", ...
    "Gain", "UA_hx_W_per_K", "Position", [260 245 390 285]);
add_block("simulink/Math Operations/Sum", path + "/Secondary_minus_Sink", ...
    "Inputs", "+-", "Position", [175 345 215 405]);
add_block("simulink/Math Operations/Gain", path + "/Q_Load_W", ...
    "Gain", "K_load_W_per_K", "Position", [260 355 390 395]);

add_block("simulink/Math Operations/Sum", path + "/Core_Energy_Balance", ...
    "Inputs", "+-", "Position", [455 55 495 125]);
add_block("simulink/Math Operations/Gain", path + "/Core_dTdt", ...
    "Gain", "1/C_core_J_per_K", "Position", [555 65 690 105]);
add_block("simulink/Math Operations/Sum", path + "/Primary_Energy_Balance", ...
    "Inputs", "+-", "Position", [455 185 495 255]);
add_block("simulink/Math Operations/Gain", path + "/Primary_dTdt", ...
    "Gain", "1/C_primary_J_per_K", "Position", [555 195 690 235]);
add_block("simulink/Math Operations/Sum", path + "/Secondary_Energy_Balance", ...
    "Inputs", "+-", "Position", [455 315 495 385]);
add_block("simulink/Math Operations/Gain", path + "/Secondary_dTdt", ...
    "Gain", "1/C_secondary_J_per_K", "Position", [555 325 690 365]);

add_block("simulink/Sources/Constant", path + "/T_core_reference", ...
    "Value", "T_core_reference_C", "Position", [835 105 950 135]);
add_block("simulink/Math Operations/Sum", path + "/Core_delta_T", ...
    "Inputs", "+-", "Position", [875 50 915 95]);
add_block("simulink/Math Operations/Gain", path + "/Fuel_Temperature_Feedback", ...
    "Gain", "alpha_fuel_pcm_per_K*1e-5", "Position", [970 55 1110 95]);
add_block("simulink/Math Operations/Gain", path + "/Fuel_Feedback_pcm", ...
    "Gain", "alpha_fuel_pcm_per_K", "Position", [970 115 1110 155]);
add_block("simulink/Math Operations/Gain", path + "/Q_HX_MW", ...
    "Gain", "1e-6", "Position", [835 235 920 275]);
add_block("simulink/Math Operations/Gain", path + "/Q_Load_MW", ...
    "Gain", "1e-6", "Position", [835 365 920 405]);

out_names = ["rho_thermal", "T_core_C", "T_primary_C", "T_secondary_C", "Q_HX_MW_out", "Q_Load_MW_out", "rho_thermal_pcm"];
out_y = [65 175 225 275 325 375 125];
for index = 1:numel(out_names)
    add_block("simulink/Sinks/Out1", path + "/" + out_names(index), ...
        "Port", string(index), "Position", [1160 out_y(index) 1190 out_y(index)+20]);
end

add_line(path, "power_norm/1", "Fission_Power_W/1");
add_line(path, "T_core/1", "Core_minus_Primary/1", "autorouting", "on");
add_line(path, "T_primary/1", "Core_minus_Primary/2", "autorouting", "on");
add_line(path, "Core_minus_Primary/1", "Q_core_to_primary_W/1");
add_line(path, "T_primary/1", "Primary_minus_Secondary/1", "autorouting", "on");
add_line(path, "T_secondary/1", "Primary_minus_Secondary/2", "autorouting", "on");
add_line(path, "Primary_minus_Secondary/1", "Q_HX_W/1");
add_line(path, "T_secondary/1", "Secondary_minus_Sink/1", "autorouting", "on");
add_line(path, "T_sink/1", "Secondary_minus_Sink/2");
add_line(path, "Secondary_minus_Sink/1", "Q_Load_W/1");

add_line(path, "Fission_Power_W/1", "Core_Energy_Balance/1");
add_line(path, "Q_core_to_primary_W/1", "Core_Energy_Balance/2");
add_line(path, "Core_Energy_Balance/1", "Core_dTdt/1");
add_line(path, "Core_dTdt/1", "T_core/1");
add_line(path, "Q_core_to_primary_W/1", "Primary_Energy_Balance/1");
add_line(path, "Q_HX_W/1", "Primary_Energy_Balance/2");
add_line(path, "Primary_Energy_Balance/1", "Primary_dTdt/1");
add_line(path, "Primary_dTdt/1", "T_primary/1");
add_line(path, "Q_HX_W/1", "Secondary_Energy_Balance/1");
add_line(path, "Q_Load_W/1", "Secondary_Energy_Balance/2");
add_line(path, "Secondary_Energy_Balance/1", "Secondary_dTdt/1");
add_line(path, "Secondary_dTdt/1", "T_secondary/1");

add_line(path, "T_core/1", "Core_delta_T/1", "autorouting", "on");
add_line(path, "T_core_reference/1", "Core_delta_T/2");
add_line(path, "Core_delta_T/1", "Fuel_Temperature_Feedback/1");
add_line(path, "Core_delta_T/1", "Fuel_Feedback_pcm/1");
add_line(path, "Fuel_Temperature_Feedback/1", "rho_thermal/1");
add_line(path, "Fuel_Feedback_pcm/1", "rho_thermal_pcm/1");
add_line(path, "T_core/1", "T_core_C/1", "autorouting", "on");
add_line(path, "T_primary/1", "T_primary_C/1", "autorouting", "on");
add_line(path, "T_secondary/1", "T_secondary_C/1", "autorouting", "on");
add_line(path, "Q_HX_W/1", "Q_HX_MW/1");
add_line(path, "Q_Load_W/1", "Q_Load_MW/1");
add_line(path, "Q_HX_MW/1", "Q_HX_MW_out/1");
add_line(path, "Q_Load_MW/1", "Q_Load_MW_out/1");
end

function build_logging_subsystem(path)
names = [ ...
    "power_norm", "beta_eff_pcm", "beff_loss_pcm", "rho_shape_pcm", ...
    "rho_thermal_pcm", "rho_effective_pcm", "rho_total_pcm", ...
    "T_core_C", "T_primary_C", "T_secondary_C", "Q_HX_MW", ...
    "Q_load_MW", "delta_zP_cm", "D_L2_percent", "rho_external_pcm"];
variables = names + "_out";
for index = 1:numel(names)
    y = 35 + (index-1)*34;
    add_block("simulink/Sources/In1", path + "/" + names(index), ...
        "Port", string(index), "Position", [25 y 55 y+20]);
    add_block("simulink/Sinks/To Workspace", path + "/Log_" + names(index), ...
        "VariableName", variables(index), "SaveFormat", "Timeseries", ...
        "Position", [135 y-4 265 y+24]);
    add_line(path, names(index) + "/1", "Log_" + names(index) + "/1");
end

add_block("simulink/Signal Routing/Mux", path + "/Reactivity_Mux", ...
    "Inputs", "4", "Position", [335 100 365 235]);
add_block("simulink/Sinks/Scope", path + "/Reactivity_Scope", ...
    "Position", [410 135 500 205]);
add_line(path, "rho_shape_pcm/1", "Reactivity_Mux/1", "autorouting", "on");
add_line(path, "rho_thermal_pcm/1", "Reactivity_Mux/2", "autorouting", "on");
add_line(path, "rho_effective_pcm/1", "Reactivity_Mux/3", "autorouting", "on");
add_line(path, "rho_external_pcm/1", "Reactivity_Mux/4", "autorouting", "on");
add_line(path, "Reactivity_Mux/1", "Reactivity_Scope/1");

add_block("simulink/Signal Routing/Mux", path + "/Temperature_Mux", ...
    "Inputs", "3", "Position", [335 275 365 380]);
add_block("simulink/Sinks/Scope", path + "/Temperature_Scope", ...
    "Position", [410 295 500 365]);
add_line(path, "T_core_C/1", "Temperature_Mux/1", "autorouting", "on");
add_line(path, "T_primary_C/1", "Temperature_Mux/2", "autorouting", "on");
add_line(path, "T_secondary_C/1", "Temperature_Mux/3", "autorouting", "on");
add_line(path, "Temperature_Mux/1", "Temperature_Scope/1");

add_block("simulink/Signal Routing/Mux", path + "/Power_Beff_Mux", ...
    "Inputs", "3", "Position", [550 100 580 205]);
add_block("simulink/Sinks/Scope", path + "/Power_Beff_Scope", ...
    "Position", [625 120 715 190]);
add_line(path, "power_norm/1", "Power_Beff_Mux/1", "autorouting", "on");
add_line(path, "beta_eff_pcm/1", "Power_Beff_Mux/2", "autorouting", "on");
add_line(path, "beff_loss_pcm/1", "Power_Beff_Mux/3", "autorouting", "on");
add_line(path, "Power_Beff_Mux/1", "Power_Beff_Scope/1");
end
