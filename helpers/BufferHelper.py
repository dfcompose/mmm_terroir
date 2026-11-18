from mmm_python import *
import json

_buf_analyzer = None

def get_analyzer():
    global _buf_analyzer
    
    if not _buf_analyzer:
        _buf_analyzer = MBufAnalysis()
    return _buf_analyzer

class BufferHelper:
    
    def __init__(self):
        pass
    
    @staticmethod
    def save_buffer_list(buffers, filename) -> None:
        data = {}
        for buf in buffers:
            split_buf = buf.split("/")
            data[split_buf[len(split_buf) - 1]] = buf
        
        with open(filename, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)
        
        pass
    
    
    @staticmethod
    def load_buffer_list(filename) -> list:
        buffers = []
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)
        
        for key in data:
            buffers.append(data[key])
        
        return buffers
    
    @staticmethod
    def analyze_buffers(buffers : list, analyses : list, filename : None | str = None, yin_settings : None | dict = None, rms_settings : None | dict = None, onset_settings : None | dict = None) -> dict:
        """
        Analyze a list of buffers. Optionally saves the analysis to a file.
        """
        output = {}
        
        for buf in buffers:
            split_buf = buf.split("/")
            output[split_buf[len(split_buf) - 1]] = {"path": buf}
        
        for analysis in analyses:
            match analysis:
                
                case "yin":
                    for buf in output:
                        if yin_settings:
                            yin_settings_copy = yin_settings.copy()
                            yin_settings_copy["path"] = output[buf]["path"]
                        else:
                            yin_settings_copy = {
                            "path": output[buf]["path"],
                            "chan": 0,
                            "start_frame": 0,
                            "min_freq": 20,
                            "max_freq": 20000.0,
                            "window_size": 1024,
                            "hop_size": 1024 // 2
                        }
                        output[buf]["yin"] = get_analyzer().yin(yin_settings_copy).tolist()
                    
                case "rms":
                    for buf in output:
                        if rms_settings:
                            rms_settings_copy = rms_settings.copy()
                            rms_settings_copy["path"] = output[buf]["path"]
                        else:
                            rms_settings_copy = {
                                "path": output[buf]["path"],
                                "chan": 0,
                                "start_frame": 0,
                                "window_size": 1024,
                                "hop_size": 1024 // 2
                                }
                        output[buf]["rms"] = get_analyzer().rms(rms_settings_copy).tolist()
                
                case "onsets":
                    for buf in output:
                        if onset_settings:
                            onset_copy = onset_settings.copy()
                            onset_copy["path"] = output[buf]["path"]
                        else:
                            onset_copy = {
                                "path": output[buf]["path"],
                                "metric": "energy",
                                "threshold": 0.8
                            }
                        output[buf]["onsets"] = get_analyzer().onset_detection(onset_copy).tolist()
                case _:
                    pass
        
        if filename:
            with open(filename, "w", encoding="utf-8") as file:
                json.dump(output, file, indent=4)
        
        return output
    
    @staticmethod
    def load_analyses(filename):
        
        with open(filename, "r", encoding="utf-8") as file:
            data = json.load(file)
        
        return data

    @staticmethod
    def save_analysis(analyses : dict, filename : str):
        
        if filename:
            with open(filename, "w", encoding="utf-8") as file:
                json.dump(analyses, file, indent=4)
        

    @staticmethod
    def analyze_slices(source_analysis : dict, target_analyses : dict,filename : None | str = None) -> dict:
        output = {}
        
        for buf in source_analysis:
            for i in range(len(source_analysis[buf]["onsets"]) - 1):
                for analysis in target_analyses:
                    if "settings" in target_analyses[analysis]:
                        output[buf] = BufferHelper.analyze_buffers([source_analysis[buf]["path"]], list(target_analyses))
        
        return output
    @staticmethod
    def _plot_yin_analyses(analyses, axis, min_confidence : float = 0.75, as_midicents : bool = False):
        import matplotlib.pyplot as plt
        analysis = analyses["yin"]
        num_points = len(analysis)
        x = [i * (1024 / 2) / 44100 for i in range(num_points)]
        y = [0.0 for i in range(num_points)]
        form_x = []
        form_y = []
        for i, val in enumerate(analysis):
            if val[1] >= min_confidence:
                form_x.append(x[i])
                if not as_midicents:
                    form_y.append(val[0])
                else:
                    form_y.append(cpsmidi(val[0]))
        
        axis.set_title("YIN")
        if axis.get_xlim()[1] < x[len(x) - 1]:
            axis.set_xlim(0, x[len(x) - 1])
        axis.plot(form_x, form_y, marker="o", linestyle="-")
        
        
        pass
    @staticmethod
    def _plot_waveform(filename, axis):
        from scipy.io import wavfile
        
        sample_rate, data = wavfile.read(filename)
        num_samps = 0
        x = []
        y = []
        
        for sample in data:
            x.append(num_samps/sample_rate)
            y.append(sample[0])
            num_samps += 1
        axis.plot(x, y, marker="o", linestyle="-")
        
    
    @staticmethod
    def _plot_rms_analyses(analysis, axis):
        import matplotlib.pyplot as plt
        num_points = len(analysis["rms"])
        
        x = [i * (1024 / 2)/44100 for i in range(num_points)]
        y = [i for i in analysis["rms"]]
        
        axis.set_title("RMS")
        if axis.get_xlim()[1] < x[len(x) - 1]:
            axis.set_xlim(0, x[len(x) - 1])
        axis.plot(x, y, marker="o", linestyle="--")
        
        pass
    
    
    @staticmethod
    def _plot_onsets(analysis, axis):
        import matplotlib.pyplot as plt
        
        num_points = len(analysis["onsets"])
        
        x = [i / 44100 for i in analysis["onsets"]]
        
        for val in x:
            axis.axvline(x=val, )
        
    
    @staticmethod
    def plot_analyses(analyses, buffers, settings : None | dict = {}):
        import matplotlib.pyplot as plt
        
        num_analyses = 0
        
        for analysis in analyses:
            if analysis != "onsets":
                num_analyses += 1
                
        print(num_analyses)
        fig, axes = plt.subplots(num_analyses, 1)
        
        axis = 0
        if num_analyses == 1:
            axes = [axes]
        if not settings:
            settings = {
                "yin": {"min_confidence": 0.50, "as_midicents": False}
            }
        elif "yin" in settings:
            if not "min_confidence" in settings["yin"]:
                settings["yin"]["min_confidence"] = 0.50 
            elif not "as_midicents" in settings["yin"]:
                settings["yin"]["as_midicents"] = False
            
        for analysis in analyses:
            for buffer in buffers:
                match analysis:
                    case "yin":
                        BufferHelper._plot_yin_analyses(buffers[buffer], axes[axis], settings["yin"]["min_confidence"], settings["yin"]["min_confidence"])
                    case "rms":
                        BufferHelper._plot_rms_analyses(buffers[buffer], axes[axis])
                    case "onsets":
                        BufferHelper._plot_onsets(buffers[buffer], axes[0])
                    case "waveform":
                        BufferHelper._plot_waveform(buffers[buffer]["path"], axes[axis])
            axis += 1
        
        plt.show()