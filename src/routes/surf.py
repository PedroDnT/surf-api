
from flask import Blueprint, jsonify
import requests
import xml.etree.ElementTree as ET

surf_bp = Blueprint("surf", __name__)

@surf_bp.route("/conditions", methods=["GET"])
def get_surf_conditions():
    city_id = "241"  # Rio de Janeiro ID from INPE API
    inpe_api_url = f"http://servicos.cptec.inpe.br/XML/cidade/{city_id}/todos/tempos/ondas.xml"

    try:
        response = requests.get(inpe_api_url)
        response.raise_for_status()  # Raise an exception for HTTP errors
        xml_data = response.content

        root = ET.fromstring(xml_data)

        city_name = root.find("nome").text if root.find("nome") is not None else "N/A"
        forecast_data = []
        for previsao in root.findall("previsao"):
            day = previsao.find("dia").text if previsao.find("dia") is not None else "N/A"
            agitacao = previsao.find("agitacao").text if previsao.find("agitacao") is not None else "N/A"
            altura = previsao.find("altura").text if previsao.find("altura") is not None else "N/A"
            direcao = previsao.find("direcao").text if previsao.find("direcao") is not None else "N/A"
            vento = previsao.find("vento").text if previsao.find("vento") is not None else "N/A"
            vento_dir = previsao.find("vento_dir").text if previsao.find("vento_dir") is not None else "N/A"
            
            forecast_data.append({
                "day": day,
                "agitacao": agitacao,
                "altura": altura,
                "direcao": direcao,
                "vento": vento,
                "vento_dir": vento_dir
            })

        return jsonify({
            "location": city_name,
            "source": "INPE CPTEC",
            "forecast": forecast_data
        })

    except requests.exceptions.RequestException as e:
        return jsonify({"error": f"Failed to fetch data from INPE API: {e}"}), 500
    except ET.ParseError as e:
        return jsonify({"error": f"Failed to parse XML from INPE API: {e}"}), 500
    except Exception as e:
        return jsonify({"error": f"An unexpected error occurred: {e}"}), 500

