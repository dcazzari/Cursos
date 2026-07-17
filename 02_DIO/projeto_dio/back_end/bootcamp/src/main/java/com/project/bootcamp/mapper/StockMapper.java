package com.project.bootcamp.mapper;

import com.project.bootcamp.model.Stock;
import com.project.bootcamp.model.StockData;
import com.project.bootcamp.model.dto.StockDTO;
import org.springframework.stereotype.Component;

import java.util.List;
import java.util.stream.Collectors;

@Component
public class StockMapper {

    public Stock toEntity(StockDTO dto) {
        return copy(dto, new Stock());
    }

    public StockDTO toDto(Stock stock) {
        return copy(stock, new StockDTO());
    }

    public List<StockDTO> toDto(List<Stock> listStock){

    return listStock.stream().map(this::toDto).collect(Collectors.toList());

    }

    private <T extends StockData> T copy(StockData source, T target) {
        target.setId(source.getId());
        target.setDate(source.getDate());
        target.setName(source.getName());
        target.setPrice(source.getPrice());
        target.setVariation(source.getVariation());
        return target;
    }
}
